import numpy as np
import pandas as pd
import pytest
import yaml
from pathlib import Path

import simulate_operations as sim

CFG = yaml.safe_load((Path(__file__).resolve().parents[1] / "config" / "simulation.yml").read_text())


def make_lines(seed=1, n_orders=400):
    rng = np.random.default_rng(seed)
    days = pd.date_range("2010-01-01", periods=120, freq="D")
    rows = []
    for i in range(n_orders):
        ts = days[rng.integers(0, len(days))] + pd.Timedelta(hours=int(rng.integers(8, 17)))
        for _ in range(int(rng.integers(1, 5))):
            code = f"{20000 + int(rng.integers(0, 12))}"
            rows.append(
                (f"{500000 + i}", code, int(rng.integers(1, 30)), ts, float(rng.choice([0.5, 2.5, 9.0])),
                 "United Kingdom" if rng.random() < 0.8 else "France")
            )
    df = pd.DataFrame(rows, columns=["invoice_no", "stock_code", "quantity", "invoice_ts", "unit_price_gbp", "country"])
    return df


def run_all(lines, seed=42):
    ss = np.random.SeedSequence(seed).spawn(3)
    uc = sim.simulate_unit_costs(lines, CFG, np.random.default_rng(ss[0]))
    sh = sim.simulate_shipments(lines, CFG, np.random.default_rng(ss[1]))
    inv = sim.simulate_inventory(lines, CFG, np.random.default_rng(ss[2]))
    return uc, sh, inv


def test_same_seed_same_output():
    lines = make_lines()
    a = run_all(lines)
    b = run_all(lines)
    for x, y in zip(a, b):
        pd.testing.assert_frame_equal(x, y)


def test_different_seed_differs():
    lines = make_lines()
    a = run_all(lines, seed=42)[0]
    b = run_all(lines, seed=7)[0]
    assert not a["unit_cost_gbp"].equals(b["unit_cost_gbp"])


def test_costs_positive_and_below_price_anchor_range():
    uc, _, _ = run_all(make_lines())
    assert (uc["unit_cost_gbp"] > 0).all()
    assert uc["cost_ratio"].between(CFG["unit_cost"]["min_ratio"], CFG["unit_cost"]["max_ratio"]).all()


def test_shipment_timestamps_ordered():
    _, sh, _ = run_all(make_lines())
    assert (sh["dispatched_ts"] >= sh["ordered_ts"]).all()
    assert (sh["delivered_ts"] >= sh["dispatched_ts"]).all()
    assert sh["invoice_no"].is_unique
    assert set(sh["dc"]) <= {CFG["shipments"]["dc_uk"], CFG["shipments"]["dc_eu"]}


def test_inventory_never_negative_and_demand_conserved():
    lines = make_lines()
    _, _, inv = run_all(lines)
    assert (inv["on_hand_units"] >= 0).all()
    assert (inv["unmet_units"] >= 0).all()
    assert (inv["unmet_units"] <= inv["demand_units"]).all()
    sold = lines[lines["quantity"] > 0].groupby("stock_code")["quantity"].sum()
    got = inv.groupby("stock_code")["demand_units"].sum()
    pd.testing.assert_series_equal(got.sort_index(), sold.sort_index(), check_names=False, check_dtype=False)


def test_product_regex_filters_non_products():
    df = pd.DataFrame(
        {
            "invoice_no": ["1"] * 5,
            "stock_code": ["85123A", "POST", "M", "gift_0001_20", "22423"],
            "quantity": [1] * 5,
            "invoice_ts": pd.Timestamp("2010-01-01"),
            "unit_price_gbp": [1.0] * 5,
            "country": ["United Kingdom"] * 5,
        }
    )
    import re

    kept = df[df["stock_code"].str.upper().str.match(CFG["product_code_regex"])]
    assert kept["stock_code"].tolist() == ["85123A", "22423"]
