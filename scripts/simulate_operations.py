"""Generate the SIMULATED operations layer (unit cost, shipments, inventory).

Real order lines in, three Parquet files out (seed from config/simulation.yml):
  data/sim/sim_unit_costs.parquet
  data/sim/sim_shipments.parquet
  data/sim/sim_inventory_daily.parquet   (large: generated, git-ignored)

Run:  python scripts/simulate_operations.py
Everything produced here is invented; see site page "How the operations data was simulated".
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def load_lines(path: Path, regex: str) -> pd.DataFrame:
    df = pd.read_parquet(path)
    # same normalisation as the dbt staging model (stock codes are case-insensitive)
    df["stock_code"] = df["stock_code"].str.strip().str.upper()
    df["invoice_no"] = df["invoice_no"].str.strip().str.upper()
    df = df[df["unit_price_gbp"] > 0]
    df = df[df["quantity"] != 0]
    df = df[df["stock_code"].str.match(regex)].copy()
    return df


# ---------------------------------------------------------------- unit cost
def simulate_unit_costs(lines: pd.DataFrame, cfg: dict, rng: np.random.Generator) -> pd.DataFrame:
    sold = lines[lines["quantity"] > 0]
    g = sold.groupby("stock_code")["unit_price_gbp"]
    med = g.median().sort_index()
    # cost anchors to the low end of the observed prices (wholesale-quantity lines sell at
    # large discounts), so cost never exceeds what bulk buyers actually paid
    anchor = g.quantile(cfg["unit_cost"]["anchor_quantile"]).sort_index()
    uc = cfg["unit_cost"]
    bounds = np.array([b["max_price"] for b in uc["bands"]])
    means = np.array([b["mean_ratio"] for b in uc["bands"]])
    band = np.searchsorted(bounds, med.to_numpy(), side="left")
    ratio = means[band] * np.exp(rng.normal(0, uc["noise_sigma"], len(med)))
    ratio = np.clip(ratio, uc["min_ratio"], uc["max_ratio"])
    return pd.DataFrame(
        {
            "stock_code": med.index,
            "median_price_gbp": med.to_numpy().round(4),
            "anchor_price_gbp": anchor.to_numpy().round(4),
            "cost_ratio": ratio.round(4),
            "unit_cost_gbp": (anchor.to_numpy() * ratio).round(4),
        }
    )


# ---------------------------------------------------------------- shipments
def simulate_shipments(lines: pd.DataFrame, cfg: dict, rng: np.random.Generator) -> pd.DataFrame:
    sc = cfg["shipments"]
    orders = (
        lines[(lines["quantity"] > 0) & (~lines["invoice_no"].str.startswith("C"))]
        .groupby("invoice_no")
        .agg(ordered_ts=("invoice_ts", "min"), country=("country", "first"))
        .reset_index()
        .sort_values("invoice_no", ignore_index=True)
    )
    n = len(orders)
    eu = set(sc["eu_countries"])
    is_uk = orders["country"].eq("United Kingdom")
    is_eu = orders["country"].isin(eu)
    orders["dc"] = np.where(is_eu, sc["dc_eu"], sc["dc_uk"])
    # lag in hours
    g = sc["dispatch_lag_hours"]
    lag = rng.gamma(g["shape"], g["scale"], n)
    ts = orders["ordered_ts"]
    md = ts.dt.month * 100 + ts.dt.day
    p = sc["peak"]
    lo = p["start_month_day"][0] * 100 + p["start_month_day"][1]
    hi = p["end_month_day"][0] * 100 + p["end_month_day"][1]
    in_peak = ((md >= lo) & (md <= hi)).to_numpy()
    spike = in_peak & (rng.random(n) < p["spike_probability"])
    lag = lag + np.where(spike, rng.exponential(p["spike_mean_hours"], n), 0.0)
    orders["dispatched_ts"] = ts + pd.to_timedelta(np.round(lag * 60), unit="m")
    # transit
    t = sc["transit_days"]
    near_eu = orders["country"].isin(
        {"EIRE", "France", "Germany", "Netherlands", "Belgium", "Channel Islands", "Denmark"}
    )
    base = np.select(
        [is_uk.to_numpy(), near_eu.to_numpy(), is_eu.to_numpy()],
        [t["uk"], t["near_eu"], t["far_eu"]],
        default=t["rest_of_world"],
    )
    k = sc["transit_gamma_shape"]
    transit = rng.gamma(k, base / k)
    orders["delivered_ts"] = orders["dispatched_ts"] + pd.to_timedelta(np.round(transit * 24 * 60), unit="m")
    orders["is_peak_order"] = in_peak
    return orders[["invoice_no", "country", "dc", "ordered_ts", "dispatched_ts", "delivered_ts", "is_peak_order"]]


# ---------------------------------------------------------------- inventory
def simulate_inventory(lines: pd.DataFrame, cfg: dict, rng: np.random.Generator) -> pd.DataFrame:
    ic = cfg["inventory"]
    sold = lines[(lines["quantity"] > 0) & (~lines["invoice_no"].str.startswith("C"))].copy()
    sold["day"] = sold["invoice_ts"].dt.normalize()
    all_days = pd.date_range(sold["day"].min(), sold["day"].max(), freq="D")
    d0 = all_days[0]
    ndays = len(all_days)
    daily = sold.groupby(["stock_code", "day"])["quantity"].sum().reset_index()
    codes = np.sort(daily["stock_code"].unique())
    cidx = {c: i for i, c in enumerate(codes)}
    demand = np.zeros((len(codes), ndays), dtype=np.float64)
    ci = daily["stock_code"].map(cidx).to_numpy()
    di = ((daily["day"] - d0).dt.days).to_numpy()
    demand[ci, di] = daily["quantity"].to_numpy()

    first = np.array([np.nonzero(r)[0][0] for r in demand])
    last = np.array([np.nonzero(r)[0][-1] for r in demand])
    active = (np.arange(ndays)[None, :] >= first[:, None]) & (np.arange(ndays)[None, :] <= last[:, None])
    n_active = active.sum(1)
    mu = demand.sum(1) / n_active
    sd = np.array([demand[i, active[i]].std() for i in range(len(codes))])
    L = rng.integers(ic["lead_time_days"][0], ic["lead_time_days"][1] + 1, len(codes))
    s = np.ceil(mu * L + ic["service_z"] * sd * np.sqrt(L))
    S = s + np.ceil(mu * ic["review_cover_days"])

    on_hand = S.copy()
    pipeline = np.zeros((len(codes), ndays + 12))  # arrivals by day index
    out_on_hand = np.zeros_like(demand)
    unmet = np.zeros_like(demand)
    on_order = np.zeros_like(demand)
    outstanding = np.zeros(len(codes))
    rows = np.arange(len(codes))
    for d in range(ndays):
        arrive = pipeline[:, d]
        on_hand += arrive
        outstanding -= arrive
        dem = demand[:, d]
        sold_d = np.minimum(on_hand, dem)
        unmet[:, d] = dem - sold_d
        on_hand = on_hand - sold_d
        pos = on_hand + outstanding
        order = (pos <= s) & active[:, d]
        qty = np.where(order, S - pos, 0.0)
        arr_day = d + L
        pipeline[rows[order], arr_day[order]] += qty[order]
        outstanding += qty
        out_on_hand[:, d] = on_hand
        on_order[:, d] = outstanding
    r_i, r_d = np.nonzero(active)
    return pd.DataFrame(
        {
            "stock_code": codes[r_i],
            "stock_date": all_days[r_d],
            "demand_units": demand[r_i, r_d].astype("int32"),
            "unmet_units": unmet[r_i, r_d].astype("int32"),
            "on_hand_units": out_on_hand[r_i, r_d].astype("int32"),
            "on_order_units": on_order[r_i, r_d].astype("int32"),
            "reorder_point": s[r_i].astype("int32"),
            "order_up_to": S[r_i].astype("int32"),
        }
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("data/uci_online_retail_ii.parquet"))
    ap.add_argument("--config", type=Path, default=Path("config/simulation.yml"))
    ap.add_argument("--out", type=Path, default=Path("data/sim"))
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    lines = load_lines(a.data, cfg["product_code_regex"])
    a.out.mkdir(parents=True, exist_ok=True)
    # separate, fixed child seeds so changing one part never changes the others
    ss = np.random.SeedSequence(cfg["seed"]).spawn(3)
    uc = simulate_unit_costs(lines, cfg, np.random.default_rng(ss[0]))
    sh = simulate_shipments(lines, cfg, np.random.default_rng(ss[1]))
    inv = simulate_inventory(lines, cfg, np.random.default_rng(ss[2]))
    uc.to_parquet(a.out / "sim_unit_costs.parquet", index=False)
    sh.to_parquet(a.out / "sim_shipments.parquet", index=False, compression="zstd")
    inv.to_parquet(a.out / "sim_inventory_daily.parquet", index=False, compression="zstd")
    print(f"unit costs {len(uc):,} | shipments {len(sh):,} | inventory rows {len(inv):,}")


if __name__ == "__main__":
    main()
