from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT_DIR / "scripts"
DATA_DYNAMIC_DIR = ROOT_DIR / "data_dynamic"
DATA_STATIC_DIR = ROOT_DIR / "data_static"
RESULTS_DIR = ROOT_DIR / "results"
MANUSCRIPT_DIR = ROOT_DIR / "Manuscript"

STATIC_CSV = DATA_STATIC_DIR / "gems_static.csv"
WELL_LIST_FILE = SCRIPTS_DIR / "all_3207_wells.txt"
PROCESSED_PICKLE = ROOT_DIR / "gems_processed_all.pkl"
INFO_RESULTS_CSV = RESULTS_DIR / "info_results_all.csv"
MERGED_RESULTS_CSV = RESULTS_DIR / "merged_info_static_all.csv"
GROUP_STATS_XLSX = RESULTS_DIR / "group_stats_all.xlsx"
GERMANY_BOUNDARY_SHP = DATA_STATIC_DIR / "germany_boundary.shp"


def ensure_results_dir() -> Path:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    return RESULTS_DIR


def require_file(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return path

