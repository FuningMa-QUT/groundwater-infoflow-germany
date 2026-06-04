from __future__ import annotations

import argparse
import pickle

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import entropy as scipy_entropy

from project_paths import INFO_RESULTS_CSV, PROCESSED_PICKLE, WELL_LIST_FILE, ensure_results_dir, require_file
from workflow_common import load_well_ids, season_from_month


def compute_entropy(probabilities: np.ndarray, base: int = 2) -> float:
    probabilities = probabilities[probabilities > 0]
    return -np.sum(probabilities * np.log(probabilities) / np.log(base))


def compute_mutual_information(binary_input: np.ndarray, response: np.ndarray, bins_y: int = 5) -> float:
    valid = ~np.isnan(binary_input) & ~np.isnan(response)
    x_valid = binary_input[valid]
    y_valid = response[valid]
    if len(y_valid) < 20:
        return 0.0

    bins = np.percentile(y_valid, np.linspace(0, 100, bins_y + 1))
    y_binned = np.clip(np.digitize(y_valid, bins) - 1, 0, bins_y - 1)
    joint_hist, _, _ = np.histogram2d(
        x_valid,
        y_binned,
        bins=[2, bins_y],
        range=[[0, 1], [0, bins_y - 1]],
    )
    joint_prob = joint_hist / joint_hist.sum()
    p_x = joint_prob.sum(axis=1)
    p_y = joint_prob.sum(axis=0)
    info = compute_entropy(p_x) + compute_entropy(p_y) - compute_entropy(joint_prob.flatten())
    return max(info, 0.0)


def surrogate_test(info_observed: float, binary_input: np.ndarray, response: np.ndarray, n_shuffle: int, bins_y: int = 5) -> tuple[bool, float]:
    shuffled = [
        compute_mutual_information(np.random.permutation(binary_input), response, bins_y=bins_y)
        for _ in range(n_shuffle)
    ]
    threshold = float(np.mean(shuffled) + 3 * np.std(shuffled))
    return info_observed > threshold, threshold


def compute_well_information(
    well_id: str,
    well_data: dict | None,
    max_lag: int = 52,
    n_thresholds: int = 20,
    n_shuffle: int = 50,
) -> list[dict]:
    if not well_data:
        return []

    recharge = np.asarray(well_data["recharge_proxy"], dtype=float)
    gwl_norm = np.asarray(well_data["gwl_norm"], dtype=float)
    dates = pd.to_datetime(well_data["date"])

    valid = ~np.isnan(recharge) & ~np.isnan(gwl_norm)
    recharge = recharge[valid]
    gwl_norm = gwl_norm[valid]
    dates = dates[valid]

    if len(recharge) < 200:
        return []

    thresholds = np.percentile(recharge, np.linspace(5, 95, n_thresholds))
    seasons: dict[str, list[int]] = {season: [] for season in ("DJF", "MAM", "JJA", "SON")}
    for index, date in enumerate(dates):
        seasons[season_from_month(date.month)].append(index)

    rows: list[dict] = []
    for season_name, indices in seasons.items():
        if len(indices) < 50:
            continue

        seasonal_recharge = recharge[indices]
        seasonal_gwl = gwl_norm[indices]
        best = {"I_max": 0.0, "tau": 0, "M": 0.0, "I_crit": 0.0, "significant": False}

        for threshold in thresholds:
            binary_input = (seasonal_recharge > threshold).astype(int)
            for lag in range(max_lag + 1):
                if lag >= len(binary_input):
                    continue
                shifted_input = binary_input[:-lag] if lag > 0 else binary_input
                shifted_response = seasonal_gwl[lag:]
                info_value = compute_mutual_information(shifted_input, shifted_response)
                if info_value <= best["I_max"]:
                    continue
                significant, critical_value = surrogate_test(
                    info_value,
                    shifted_input,
                    shifted_response,
                    n_shuffle=n_shuffle,
                )
                if significant:
                    best = {
                        "I_max": float(info_value),
                        "tau": int(lag),
                        "M": float(threshold),
                        "I_crit": float(critical_value),
                        "significant": True,
                    }

        if not best["significant"]:
            continue

        binary_best = (seasonal_recharge > best["M"]).astype(int)
        p_full, _ = np.histogram(seasonal_gwl, bins=10, density=True)
        p_dry, _ = np.histogram(seasonal_gwl[binary_best == 0], bins=10, density=True) if np.any(binary_best == 0) else (p_full, None)
        p_wet, _ = np.histogram(seasonal_gwl[binary_best == 1], bins=10, density=True) if np.any(binary_best == 1) else (p_full, None)
        i_s0 = float(scipy_entropy(p_dry, p_full))
        i_s1 = float(scipy_entropy(p_wet, p_full))
        ratio = float(i_s0 / i_s1) if i_s1 > 0 else np.inf

        rows.append(
            {
                "Well": well_id,
                "Season": season_name,
                "I_max": best["I_max"],
                "tau": best["tau"],
                "M": best["M"],
                "I_s0": i_s0,
                "I_s1": i_s1,
                "ratio": ratio,
                "significant": True,
            }
        )

    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute seasonal information-flow metrics for all wells.")
    parser.add_argument("--jobs", type=int, default=-1, help="Number of parallel jobs.")
    parser.add_argument("--max-lag", type=int, default=52, help="Maximum lag in weeks.")
    parser.add_argument("--n-thresholds", type=int, default=20, help="Number of recharge thresholds.")
    parser.add_argument("--n-shuffle", type=int, default=50, help="Number of surrogate shuffles.")
    parser.add_argument("--resume", action="store_true", help="Skip wells already present in the results CSV.")
    args = parser.parse_args()

    ensure_results_dir()
    require_file(PROCESSED_PICKLE)
    well_ids = load_well_ids(WELL_LIST_FILE)

    done_wells: set[str] = set()
    if args.resume and INFO_RESULTS_CSV.exists():
        done_wells = set(pd.read_csv(INFO_RESULTS_CSV)["Well"].astype(str).unique())
        well_ids = [well_id for well_id in well_ids if well_id not in done_wells]
        print(f"Resume mode: skipping {len(done_wells)} finished wells, {len(well_ids)} left.")

    if not well_ids:
        print("No wells left to process.")
        return

    with PROCESSED_PICKLE.open("rb") as handle:
        dynamic = pickle.load(handle)["dynamic"]

    results_nested = Parallel(n_jobs=args.jobs, verbose=10)(
        delayed(compute_well_information)(
            well_id,
            dynamic.get(well_id),
            max_lag=args.max_lag,
            n_thresholds=args.n_thresholds,
            n_shuffle=args.n_shuffle,
        )
        for well_id in well_ids
    )

    rows = [row for well_rows in results_nested for row in well_rows]
    if not rows:
        print("No significant results were generated.")
        return

    new_results = pd.DataFrame(rows)
    if args.resume and INFO_RESULTS_CSV.exists():
        existing = pd.read_csv(INFO_RESULTS_CSV)
        new_results = pd.concat([existing, new_results], ignore_index=True)

    new_results.to_csv(INFO_RESULTS_CSV, index=False)
    print(f"Saved {len(new_results)} rows to {INFO_RESULTS_CSV}")


if __name__ == "__main__":
    main()
