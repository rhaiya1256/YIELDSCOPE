"""Prepare the first YIELDSCOPE data package.

The daily CBM trade report's same-day weighted average yield is the supervised
label. Predictor features are lagged and are therefore available before the
label date. The 04-Dec NTRP report is used only as a supplementary reference
for overlapping ISINs; it is not treated as the official CBM Security Master.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import pandas as pd

RAW_COLUMNS = {
    "Trade Date": "trade_date",
    "ISIN": "isin",
    "Last Trade Price (in Rs.)": "last_trade_price_rs",
    "Last Trade Value (Rs. in lacs)": "last_trade_value_lakhs",
    "Total Trade Value (Rs. in lacs)": "total_trade_value_lakhs",
    "Last Trade Yield (YTM) (Annualized) (%)": "last_trade_yield_pct",
    "Weighted Average Price  (Rs.)": "weighted_average_price_rs",
    "Weighted Average Yield (YTM) (%)": "weighted_average_yield_pct",
}
NUMERIC_COLUMNS = [c for c in RAW_COLUMNS.values() if c not in {"trade_date", "isin"}]


def load_trade_files(folder: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    paths = sorted(folder.glob("cbm_trd*.csv"))
    if not paths:
        raise FileNotFoundError(f"No cbm_trd*.csv files found in {folder}")

    frames, manifest = [], []
    for path in paths:
        frame = pd.read_csv(path)
        missing = set(RAW_COLUMNS) - set(frame.columns)
        if missing:
            raise ValueError(f"{path.name} is missing columns: {sorted(missing)}")
        frame = frame[list(RAW_COLUMNS)].rename(columns=RAW_COLUMNS)
        frame["source_file"] = path.name
        frame["trade_date"] = pd.to_datetime(
            frame["trade_date"], format="%d-%b-%Y", errors="coerce"
        )
        frame["isin"] = frame["isin"].astype("string").str.strip().str.upper()
        for col in NUMERIC_COLUMNS:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
        manifest.append({
            "source_file": path.name,
            "rows": int(len(frame)),
            "trade_dates": ";".join(sorted(frame["trade_date"].dropna().dt.strftime("%Y-%m-%d").unique())),
        })
        frames.append(frame)

    data = pd.concat(frames, ignore_index=True)
    before = len(data)
    # Exact duplicate records are removed. This protects against duplicate uploads.
    data = data.drop_duplicates(
        subset=[c for c in data.columns if c != "source_file"], keep="first"
    )
    duplicate_count = before - len(data)
    data = data.dropna(subset=["trade_date", "isin"])
    data = data.sort_values(["isin", "trade_date"]).reset_index(drop=True)
    manifest_df = pd.DataFrame(manifest)
    return data, manifest_df.assign(exact_duplicates_removed_from_combined=int(duplicate_count))


def add_lagged_features(data: pd.DataFrame) -> pd.DataFrame:
    """Create predictors using only observations before the current trade date."""
    out = data.copy()
    grouped = out.groupby("isin", sort=False)
    out["previous_trade_date"] = grouped["trade_date"].shift(1)
    out["previous_yield_pct"] = grouped["weighted_average_yield_pct"].shift(1)
    out["previous_price_rs"] = grouped["weighted_average_price_rs"].shift(1)
    out["previous_total_trade_value_lakhs"] = grouped["total_trade_value_lakhs"].shift(1)
    out["prior_observation_count"] = grouped.cumcount()
    out["days_since_previous_trade"] = (
        out["trade_date"] - out["previous_trade_date"]
    ).dt.days

    for source, target in [
        ("weighted_average_yield_pct", "prior_5obs_mean_yield_pct"),
        ("weighted_average_price_rs", "prior_5obs_mean_price_rs"),
        ("total_trade_value_lakhs", "prior_5obs_mean_trade_value_lakhs"),
    ]:
        out[target] = grouped[source].transform(
            lambda s: s.shift(1).rolling(window=5, min_periods=1).mean()
        )
    out["prior_5obs_std_yield_pct"] = grouped["weighted_average_yield_pct"].transform(
        lambda s: s.shift(1).rolling(window=5, min_periods=2).std()
    )

    # Same-day values are labels / reference observations, never model features.
    out = out.rename(columns={
        "weighted_average_yield_pct": "target_weighted_average_yield_pct",
        "weighted_average_price_rs": "target_weighted_average_price_rs",
    })
    out["flag_yield_review_lt_1_or_gt_25_pct"] = (
        (out["target_weighted_average_yield_pct"] < 1)
        | (out["target_weighted_average_yield_pct"] > 25)
    )
    out["flag_price_review_lt_50_or_gt_150_rs"] = (
        (out["target_weighted_average_price_rs"] < 50)
        | (out["target_weighted_average_price_rs"] > 150)
    )
    out["has_prior_trade_history_in_sample"] = out["previous_yield_pct"].notna()
    return out.sort_values(["trade_date", "isin"]).reset_index(drop=True)


def load_ntrp_reference(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    ref = pd.read_csv(path, header=5, dtype="string")
    ref.columns = [str(c).strip() for c in ref.columns]
    if "ISIN" not in ref.columns:
        raise ValueError("NTRP reference file does not contain an ISIN column")
    ref["ISIN"] = ref["ISIN"].astype("string").str.strip().str.upper()
    ref = ref.dropna(subset=["ISIN"]).drop_duplicates("ISIN", keep="last")
    return ref


def enrich_with_reference(features: pd.DataFrame, ref: pd.DataFrame) -> pd.DataFrame:
    if ref.empty:
        out = features.copy()
        out["metadata_match"] = False
        return out
    keep = [c for c in [
        "ISIN", "Sectype", "Security", "Issue Name", "Issue Desc", "Issuer",
        "Face Value", "Issue Date", "Maturity Date", "Coupon Frequency",
        "Day Count Convention", "Status"
    ] if c in ref.columns]
    static = ref[keep].rename(columns={
        "ISIN": "isin",
        "Sectype": "instrument_type_ntrp",
        "Security": "security_code_ntrp",
        "Issue Name": "issue_name_ntrp",
        "Issue Desc": "issue_description_ntrp",
        "Issuer": "issuer_ntrp",
        "Face Value": "face_value_ntrp_rs",
        "Issue Date": "issue_date_ntrp",
        "Maturity Date": "maturity_date_ntrp",
        "Coupon Frequency": "coupon_frequency_ntrp",
        "Day Count Convention": "day_count_convention_ntrp",
        "Status": "listing_status_ntrp",
    })
    static["face_value_ntrp_rs"] = pd.to_numeric(static.get("face_value_ntrp_rs"), errors="coerce")
    static["issue_date_ntrp"] = pd.to_datetime(static.get("issue_date_ntrp"), format="%d-%b-%Y", errors="coerce")
    static["maturity_date_ntrp"] = pd.to_datetime(static.get("maturity_date_ntrp"), format="%d-%b-%Y", errors="coerce")
    # The report's Issue Name is inconsistently formatted. Parse a coupon only
    # where an explicit percent sign is present; do not infer missing rates.
    coupon_text = static.get("issue_name_ntrp", pd.Series(index=static.index, dtype="string"))
    static["coupon_rate_ntrp_pct"] = pd.to_numeric(
        coupon_text.str.extract(r"([0-9]+(?:\.[0-9]+)?)\s*%", expand=False),
        errors="coerce",
    )
    out = features.merge(static, on="isin", how="left", validate="many_to_one")
    out["metadata_match"] = out["issuer_ntrp"].notna()
    out["remaining_maturity_years_ntrp"] = (
        (out["maturity_date_ntrp"] - out["trade_date"]).dt.days / 365.25
    )
    return out


def clean_curve(path: Path, output_path: Path) -> int:
    if not path.exists():
        return 0
    curve = pd.read_csv(path)
    curve = curve[pd.to_numeric(curve.get("Tenor (Years)"), errors="coerce").notna()].copy()
    for col in ["Tenor (Years)", "YTM Median (%)", "Qualified Trades", "Raw Trade Count"]:
        if col in curve:
            curve[col] = pd.to_numeric(curve[col], errors="coerce")
    curve.to_csv(output_path, index=False)
    return int(len(curve))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-trades", type=Path, default=Path("data/raw/cbm_trades"))
    parser.add_argument("--raw-reference", type=Path, default=Path("data/raw/reference"))
    parser.add_argument("--processed", type=Path, default=Path("data/processed"))
    parser.add_argument("--reports", type=Path, default=Path("reports"))
    args = parser.parse_args()
    args.processed.mkdir(parents=True, exist_ok=True)
    args.reports.mkdir(parents=True, exist_ok=True)

    trades, manifest = load_trade_files(args.raw_trades)
    features = add_lagged_features(trades)
    ntrp_path = args.raw_reference / "ntrp_instrument_reference_2026-12-01.csv"
    ref = load_ntrp_reference(ntrp_path)
    enriched = enrich_with_reference(features, ref)

    # Save trade data and metadata-enriched variants.
    clean = trades.copy()
    clean["trade_date"] = clean["trade_date"].dt.strftime("%Y-%m-%d")
    clean.to_csv(args.processed / "cbm_trades_clean.csv", index=False)

    for col in ["trade_date", "previous_trade_date", "issue_date_ntrp", "maturity_date_ntrp"]:
        if col in enriched:
            enriched[col] = pd.to_datetime(enriched[col], errors="coerce").dt.strftime("%Y-%m-%d")
    enriched.to_csv(args.processed / "cbm_trades_enriched.csv", index=False)

    matched = enriched[enriched["metadata_match"]].copy()
    matched.to_csv(args.processed / "matched_trades_enriched.csv", index=False)
    model_candidates = matched[matched["has_prior_trade_history_in_sample"]].copy()
    model_candidates.to_csv(args.processed / "model_candidate_rows.csv", index=False)

    manifest.to_csv(args.processed / "source_manifest.csv", index=False)
    if not ref.empty:
        ref.to_csv(args.processed / "ntrp_reference_separate.csv", index=False)
    curve_rows = clean_curve(
        args.raw_reference / "retailbonds_yield_curve_2026-12-04.csv",
        args.processed / "retailbonds_yield_curve_clean.csv",
    )

    # Quality summary.
    trade_isins = set(trades["isin"].dropna())
    ref_isins = set(ref["ISIN"].dropna()) if not ref.empty else set()
    target_yield = features["target_weighted_average_yield_pct"]
    target_price = features["target_weighted_average_price_rs"]
    date_counts = trades.groupby("trade_date").size()
    summary = {
        "trade_rows_after_exact_deduplication": int(len(trades)),
        "unique_trade_isins": int(trades["isin"].nunique()),
        "trade_date_count": int(trades["trade_date"].nunique()),
        "first_trade_date": str(trades["trade_date"].min().date()),
        "last_trade_date": str(trades["trade_date"].max().date()),
        "trade_rows_with_prior_history_in_sample": int(features["has_prior_trade_history_in_sample"].sum()),
        "trade_rows_without_prior_history_in_sample": int((~features["has_prior_trade_history_in_sample"]).sum()),
        "ntrp_reference_rows": int(len(ref)),
        "ntrp_unique_isins": int(len(ref_isins)),
        "trade_isin_overlap_with_ntrp": int(len(trade_isins & ref_isins)),
        "trade_isin_overlap_pct": round(100 * len(trade_isins & ref_isins) / max(1, len(trade_isins)), 2),
        "trade_rows_with_ntrp_metadata": int(enriched["metadata_match"].sum()),
        "trade_rows_with_ntrp_metadata_pct": round(100 * enriched["metadata_match"].mean(), 2),
        "matched_rows_with_prior_history": int(len(model_candidates)),
        "matched_rows_with_coupon_parsed_from_explicit_percent": int(matched["coupon_rate_ntrp_pct"].notna().sum()),
        "matched_rows_missing_maturity": int(matched["maturity_date_ntrp"].isna().sum()),
        "ntrp_credit_rating_populated": int(ref["Credit Rating"].notna().sum()) if "Credit Rating" in ref else 0,
        "yield_curve_snapshot_rows": curve_rows,
        "target_yield_min_pct": float(target_yield.min()),
        "target_yield_median_pct": float(target_yield.median()),
        "target_yield_max_pct": float(target_yield.max()),
        "yield_review_flags_lt_1_or_gt_25_pct": int(features["flag_yield_review_lt_1_or_gt_25_pct"].sum()),
        "price_review_flags_lt_50_or_gt_150_rs": int(features["flag_price_review_lt_50_or_gt_150_rs"].sum()),
        "rows_per_date": {str(k.date()): int(v) for k, v in date_counts.items()},
    }
    (args.processed / "dataset_summary.json").write_text(json.dumps(summary, indent=2))

    report = [
        "# YIELDSCOPE – Initial data quality report",
        "",
        "## Dataset size",
        f"- Clean trade observations: **{len(trades):,}**",
        f"- Unique traded ISINs: **{trades['isin'].nunique():,}**",
        f"- Trading dates: **{trades['trade_date'].nunique()}** ({trades['trade_date'].min().date()} to {trades['trade_date'].max().date()})",
        f"- Rows with a previous observation in this uploaded sample: **{features['has_prior_trade_history_in_sample'].sum():,}**",
        "",
        "## Reference-data join",
        "The 01-Dec-2026 NSE file supplied as a supplementary instrument reference is headed **Negotiated Trade Reporting Platform**. It is not labelled as the CBM Security Master, so this package does not misrepresent it as such.",
        f"- Reference rows / unique ISINs: **{len(ref):,} / {len(ref_isins):,}**",
        f"- Trade ISINs matched: **{len(trade_isins & ref_isins):,} of {len(trade_isins):,} ({summary['trade_isin_overlap_pct']}%)**",
        f"- Trade observations with reference fields: **{summary['trade_rows_with_ntrp_metadata']:,} of {len(trades):,} ({summary['trade_rows_with_ntrp_metadata_pct']}%)**",
        f"- Credit ratings populated in this reference report: **{summary['ntrp_credit_rating_populated']}**",
        "Coupon rate was parsed only when the Issue Name contained an explicit percent sign. Missing values were not guessed.",
        "",
        "## Yield-curve reference",
        f"The RetailBonds snapshot dated 2026-12-04 contains **{curve_rows} tenor buckets**. It is stored separately and is not joined to earlier trade dates because it is a later-dated snapshot, not a daily historical curve.",
        "",
        "## Data-quality flags (not removed)",
        f"- Yield observations below 1% or above 25%: **{summary['yield_review_flags_lt_1_or_gt_25_pct']}**",
        f"- Price observations below ₹50 or above ₹150: **{summary['price_review_flags_lt_50_or_gt_150_rs']}**",
        "These are review flags only. They are not automatically discarded because instrument structure and quotation conventions have not yet been verified.",
        "",
        "## Important limitations",
        "1. Eleven trading dates are not enough to claim robust real-market generalisation or production-grade calibration.",
        "2. The trade files provide observed yields/prices only for traded instruments on those dates; they do not provide ground-truth prices for bonds that did not trade.",
        "3. Credit ratings are absent from the supplied reference report.",
        "4. The RetailBonds 2026-12-04 curve is a later snapshot and must not be used as a historical feature for November/December 1 labels.",
        "5. The model target in this first phase is the observed weighted-average YTM. A credit-spread target requires benchmark yields aligned to each historical trade date.",
        "",
        "## Next data requirement",
        "Obtain the actual CBM Security Master (or another verified static bond reference) and longer historical CBM trade reports. Prefer several months of daily observations. Then confirm coupon, maturity, frequency, day-count and rating fields before final model training.",
    ]
    (args.reports / "data_quality_report.md").write_text("\n".join(report) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
