import pandas as pd

import get_data


def _sheet():
    return pd.DataFrame(
        {
            "Invoice": [489434, "C489449"],
            "StockCode": [85048, "22350"],
            "Description": ["A", None],
            "Quantity": [12, -1],
            "InvoiceDate": ["2009-12-01 07:45", "2009-12-01 10:33"],
            "Price": [6.95, 2.95],
            "Customer ID": [13085.0, None],
            "Country": ["United Kingdom", "France"],
        }
    )


def test_convert_types_and_names():
    out = get_data.convert([_sheet(), _sheet()])
    assert list(out.columns) == list(get_data.COLUMNS.values())
    assert len(out) == 4
    assert out["invoice_no"].tolist()[:2] == ["489434", "C489449"]
    assert str(out["customer_id"].dtype) == "Int64"
    assert pd.isna(out["customer_id"].iloc[1])
    assert out["quantity"].dtype == "int32"
    assert pd.api.types.is_datetime64_any_dtype(out["invoice_ts"])
