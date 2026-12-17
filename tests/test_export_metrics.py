import datetime as dt
import os
from pathlib import Path

import duckdb
import pandas as pd
import pytest

import export_metrics as em

ROOT = Path(__file__).resolve().parents[1]
WAREHOUSE = Path(os.environ.get("DBT_DUCKDB_PATH", ROOT / "retail.duckdb"))
METRICS_DB = ROOT / "evidence" / "sources" / "retail" / "retail_metrics.duckdb"


def test_tidy_renames_parses_dates_and_drops_null_keys():
    df = pd.DataFrame(
        {
            "metric_time__month": ["2010-01-01T00:00:00", "2010-02-01T00:00:00", None],
            "order__country": ["France", None, "Spain"],
            "revenue": [1.0, 2.0, 3.0],
        }
    )
    out = em.tidy(df, {"metric_time__month": "month", "order__country": "country"}, ["month", "country"])
    assert list(out.columns) == ["month", "country", "revenue"]
    assert len(out) == 1
    assert out["month"].iloc[0] == dt.date(2010, 1, 1)


needs_data = pytest.mark.skipif(
    not (WAREHOUSE.exists() and METRICS_DB.exists()), reason="needs a built warehouse and metrics database"
)


@needs_data
def test_metric_cross_check_revenue_orders_return_rate():
    """Recompute 3 headline metrics straight from the marts and compare with the MetricFlow export."""
    wh = duckdb.connect(str(WAREHOUSE), read_only=True)
    mt = duckdb.connect(str(METRICS_DB), read_only=True)
    sql = wh.execute(
        """
        select o.m, o.revenue, o.orders, coalesce(r.returns, 0) / o.revenue as return_rate
        from (select date_trunc('month', order_date) m, sum(revenue_gbp) revenue, count(*) orders
              from marts.fct_orders group by 1) o
        left join (select date_trunc('month', return_date) m, sum(refund_gbp) returns
                   from marts.fct_returns group by 1) r using (m)
        order by 1
        """
    ).fetchdf()
    exp = mt.execute("select month, revenue, orders, return_rate from m_monthly order by month").fetchdf()
    assert len(sql) == len(exp)
    pd.testing.assert_series_equal(sql["revenue"], exp["revenue"], check_names=False, rtol=1e-9)
    pd.testing.assert_series_equal(sql["orders"].astype("int64"), exp["orders"].astype("int64"), check_names=False)
    pd.testing.assert_series_equal(sql["return_rate"], exp["return_rate"], check_names=False, rtol=1e-9)
