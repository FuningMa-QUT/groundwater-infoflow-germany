from __future__ import annotations

import pandas as pd

from project_paths import GROUP_STATS_XLSX, INFO_RESULTS_CSV, MERGED_RESULTS_CSV, RESULTS_DIR, STATIC_CSV, ensure_results_dir, require_file
from workflow_common import add_depth_bins


def finite_median(series: pd.Series) -> float:
    finite = series.replace([float("inf"), float("-inf")], pd.NA).dropna()
    return float(finite.median()) if not finite.empty else float("nan")


def main() -> None:
    ensure_results_dir()
    info_df = pd.read_csv(require_file(INFO_RESULTS_CSV))
    static_df = pd.read_csv(require_file(STATIC_CSV))

    merged = info_df.merge(static_df, left_on="Well", right_on="MW_ID", how="left")
    merged = add_depth_bins(merged)
    merged.to_csv(MERGED_RESULTS_CSV, index=False)

    season_summary = merged.groupby("Season", observed=True).agg(
        wells=("Well", "nunique"),
        samples=("Well", "size"),
        median_tau=("tau", "median"),
        median_imax=("I_max", "median"),
        median_threshold=("M", "median"),
        median_ratio=("ratio", finite_median),
        pct_long_memory=("tau", lambda values: (values >= 26).mean() * 100),
        pct_ratio_inf=("ratio", lambda values: (values == float("inf")).mean() * 100),
    )

    aquifer_summary = merged.groupby("AquiferMed", observed=True).agg(
        samples=("Well", "size"),
        wells=("Well", "nunique"),
        median_tau=("tau", "median"),
        median_imax=("I_max", "median"),
        median_ratio=("ratio", finite_median),
        pct_long_memory=("tau", lambda values: (values >= 26).mean() * 100),
    )

    depth_summary = merged.groupby("Depth_bin", observed=True).agg(
        samples=("Well", "size"),
        wells=("Well", "nunique"),
        median_tau=("tau", "median"),
        median_imax=("I_max", "median"),
        median_ratio=("ratio", finite_median),
    )

    season_summary.to_csv(RESULTS_DIR / "season_summary.csv")
    aquifer_summary.to_csv(RESULTS_DIR / "aquifer_summary.csv")
    depth_summary.to_csv(RESULTS_DIR / "depth_summary.csv")

    try:
        with pd.ExcelWriter(GROUP_STATS_XLSX) as writer:
            merged.to_excel(writer, sheet_name="merged_data", index=False)
            season_summary.to_excel(writer, sheet_name="season_summary")
            aquifer_summary.to_excel(writer, sheet_name="aquifer_summary")
            depth_summary.to_excel(writer, sheet_name="depth_summary")
        print(f"Saved grouped summaries to {GROUP_STATS_XLSX}")
    except ModuleNotFoundError as exc:
        print(f"Skipped Excel export because a dependency is missing: {exc}")

    print(f"Saved merged results to {MERGED_RESULTS_CSV}")
    print(f"Saved CSV summaries to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
