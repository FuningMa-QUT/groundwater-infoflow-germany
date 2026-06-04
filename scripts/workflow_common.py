from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from project_paths import (
    GERMANY_BOUNDARY_SHP,
    INFO_RESULTS_CSV,
    MERGED_RESULTS_CSV,
    PROCESSED_PICKLE,
    STATIC_CSV,
    WELL_LIST_FILE,
    require_file,
)


SEASON_ORDER = ["DJF", "MAM", "JJA", "SON"]
AQUIFER_ORDER = ["Porous", "PorousAndFractured", "KarsticAndFractured"]


def configure_matplotlib(base_font_size: float = 12.0) -> None:
    import matplotlib.pyplot as plt

    plt.rcParams["font.family"] = "Times New Roman"
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["axes.linewidth"] = 1.2
    plt.rcParams["xtick.major.width"] = 1.2
    plt.rcParams["ytick.major.width"] = 1.2
    plt.rcParams["figure.dpi"] = 300
    plt.rcParams["savefig.dpi"] = 600
    plt.rcParams["font.size"] = base_font_size


def season_from_month(month: int) -> str:
    if month in (12, 1, 2):
        return "DJF"
    if month in (3, 4, 5):
        return "MAM"
    if month in (6, 7, 8):
        return "JJA"
    return "SON"


def add_depth_bins(df: pd.DataFrame, column: str = "Depth") -> pd.DataFrame:
    result = df.copy()
    result["Depth_bin"] = pd.cut(
        result[column],
        bins=[0, 15, 30, 60, 100, np.inf],
        labels=[
            "Shallow(<15m)",
            "Medium(15-30m)",
            "Deep(30-60m)",
            "VeryDeep(60-100m)",
            "DeepAquifer(>100m)",
        ],
    )
    return result


def load_well_ids(path: Path | None = None) -> list[str]:
    import ast

    path = require_file(path or WELL_LIST_FILE)
    content = path.read_text(encoding="utf-8").strip()
    start = content.find("[")
    end = content.rfind("]") + 1
    if start == -1 or end <= start:
        raise ValueError(f"Could not parse well list from {path}")
    well_ids = ast.literal_eval(content[start:end])
    if not isinstance(well_ids, list):
        raise ValueError(f"Well list in {path} is not a list")
    return well_ids


def load_static_data() -> pd.DataFrame:
    return pd.read_csv(require_file(STATIC_CSV))


def load_info_results() -> pd.DataFrame:
    df = pd.read_csv(require_file(INFO_RESULTS_CSV))
    df["Season"] = pd.Categorical(df["Season"], categories=SEASON_ORDER, ordered=True)
    return df


def load_merged_results() -> pd.DataFrame:
    df = pd.read_csv(require_file(MERGED_RESULTS_CSV))
    df["Season"] = pd.Categorical(df["Season"], categories=SEASON_ORDER, ordered=True)
    if "AquiferMed" in df.columns:
        df["AquiferMed"] = pd.Categorical(df["AquiferMed"], categories=AQUIFER_ORDER, ordered=True)
    return df


def load_processed_dynamic() -> dict[str, dict]:
    with require_file(PROCESSED_PICKLE).open("rb") as handle:
        return pickle.load(handle)["dynamic"]


def boundary_shapefile() -> Path:
    return require_file(GERMANY_BOUNDARY_SHP)

