from __future__ import annotations

import argparse
import pickle

import numpy as np
import pandas as pd

from project_paths import DATA_DYNAMIC_DIR, PROCESSED_PICKLE, STATIC_CSV, require_file
from workflow_common import load_well_ids


def load_dynamic_well(well_id: str) -> dict | None:
    csv_path = DATA_DYNAMIC_DIR / f"{well_id}.csv"
    if not csv_path.exists():
        print(f"Skipping missing file: {csv_path}")
        return None

    df = pd.read_csv(csv_path, low_memory=False)
    date_col = df.columns[0]
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col]).sort_values(date_col).reset_index(drop=True)

    required_columns = ["GWL", "HYRAS_pr", "DWD_evapo_p"]
    missing = [column for column in required_columns if column not in df.columns]
    if missing:
        print(f"Skipping {well_id}: missing columns {missing}")
        return None

    gwl = df["GWL"].to_numpy(dtype=float)
    precip = df["HYRAS_pr"].to_numpy(dtype=float)
    pet = df["DWD_evapo_p"].to_numpy(dtype=float)
    recharge_proxy = np.maximum(precip - pet, 0.0)

    gwl_mean = np.nanmean(gwl)
    gwl_std = np.nanstd(gwl)
    gwl_norm = (gwl - gwl_mean) / gwl_std if gwl_std > 0 else gwl

    return {
        "date": df[date_col].to_numpy(),
        "gwl": gwl,
        "gwl_norm": gwl_norm,
        "precip": precip,
        "pet": pet,
        "recharge_proxy": recharge_proxy,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the processed groundwater pickle.")
    parser.add_argument("--well-list", default=None, help="Optional path to WELL_IDS file.")
    args = parser.parse_args()

    well_ids = load_well_ids(require_file(args.well_list) if args.well_list else None)
    static_df = pd.read_csv(require_file(STATIC_CSV))

    dynamic = {}
    for index, well_id in enumerate(well_ids, start=1):
        record = load_dynamic_well(well_id)
        if record is not None:
            dynamic[well_id] = record
        if index % 250 == 0 or index == len(well_ids):
            print(f"Loaded {index}/{len(well_ids)} wells")

    processed = {"static": static_df, "dynamic": dynamic}
    with PROCESSED_PICKLE.open("wb") as handle:
        pickle.dump(processed, handle)

    print(f"Saved processed dataset to {PROCESSED_PICKLE}")
    print(f"Dynamic wells loaded: {len(dynamic)}")


if __name__ == "__main__":
    main()
