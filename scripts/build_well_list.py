from __future__ import annotations

from project_paths import STATIC_CSV, WELL_LIST_FILE, require_file

import pandas as pd


def main() -> None:
    static_df = pd.read_csv(require_file(STATIC_CSV))
    well_ids = static_df["MW_ID"].dropna().astype(str).unique().tolist()
    WELL_LIST_FILE.write_text(f"WELL_IDS = {well_ids}\n", encoding="utf-8")
    print(f"Saved {len(well_ids)} well ids to {WELL_LIST_FILE}")


if __name__ == "__main__":
    main()
