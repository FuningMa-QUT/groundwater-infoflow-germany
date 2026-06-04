# Groundwater information-flow analysis across Germany

Code-only repository for the analysis behind the manuscript:

**Nationwide information flows reveal long-term memory and asymmetric groundwater responses to recharge across Germany**

This repository quantifies seasonal information transfer from effective recharge to groundwater levels across the Germany-wide GEMS-GER monitoring network. The workflow combines weekly well records, static site attributes, and an information-theoretic framework to estimate:

- maximum mutual information (`I_max`)
- optimal lag time (`tau`)
- critical recharge threshold (`M`)
- dry/wet asymmetry ratio (`I_s0 / I_s1`)

## Repository structure

```text
.
|-- data_dynamic/     # weekly MW_*.csv files (not tracked)
|-- data_static/      # static attributes and Germany boundary shapefile (not tracked)
|-- results/          # generated outputs (not tracked)
`-- scripts/          # core workflow, summaries, statistics, and figure scripts
```

## Required inputs

Place the following files before running the workflow:

- `data_static/gems_static.csv`
- `data_static/germany_boundary.shp` and its companion shapefile files
- `data_dynamic/MW_*.csv`

## Core workflow

Run from the repository root:

```powershell
C:\Users\PC\.conda\envs\geo_ai\python.exe scripts\run_workflow.py --resume
```

The core workflow executes:

1. `scripts/build_well_list.py`
2. `scripts/build_processed_dataset.py`
3. `scripts/compute_information_flow.py`
4. `scripts/export_summary_tables.py`

## Main scripts

### Workflow

- `scripts/run_workflow.py`  
  Orchestrates the end-to-end core pipeline.

- `scripts/build_well_list.py`  
  Builds `all_3207_wells.txt` from `gems_static.csv`.

- `scripts/build_processed_dataset.py`  
  Loads per-well weekly time series and creates `gems_processed_all.pkl`.

- `scripts/compute_information_flow.py`  
  Computes seasonal information-flow metrics for each well.

- `scripts/export_summary_tables.py`  
  Merges dynamic results with static metadata and exports summary tables.

### Summaries and statistical analysis

- `scripts/summarize_full_results.py`
- `scripts/run_nonparametric_tests.py`

### Figure generation

- `scripts/plot_seasonal_information_metrics.py`
- `scripts/plot_tau_cdf.py`
- `scripts/plot_spatial_dual_maps.py`
- `scripts/plot_spatial_tau_map.py`
- `scripts/plot_latitudinal_tau_gradient.py`
- `scripts/plot_well_locations.py`
- `scripts/plot_hydrogeology_boxplots.py`
- `scripts/plot_spatial_overview.py`
- `scripts/plot_case_study_diagnostics.py`

## Key outputs

Core workflow outputs:

- `scripts/all_3207_wells.txt`
- `gems_processed_all.pkl`
- `results/info_results_all.csv`
- `results/merged_info_static_all.csv`
- `results/season_summary.csv`
- `results/aquifer_summary.csv`
- `results/depth_summary.csv`

Representative figure outputs:

- `results/figure_01_seasonal_information_metrics.png`
- `results/figure_02_tau_cdf.png`
- `results/figure_03_spatial_dual_maps.png`
- `results/figure_04_latitudinal_tau_gradient.png`
- `results/figure_05_hydrogeology_boxplots.png`
- `results/figure_case_study_diagnostics.png`

## Installation

Install dependencies with:

```powershell
C:\Users\PC\.conda\envs\geo_ai\python.exe -m pip install -r requirements.txt
```

## Dependencies

Main Python packages:

- `numpy`
- `pandas`
- `scipy`
- `matplotlib`
- `seaborn`
- `joblib`
- `geopandas`
- `pyproj`
- `matplotlib-scalebar`
- `scikit-posthocs`
- `openpyxl` (optional but recommended for Excel export)

## Reproducibility notes

- All scripts use paths relative to the repository root.
- This package intentionally excludes raw data, manuscript files, and historical backups.
- If `openpyxl` is unavailable, summary tables are still exported as CSV.
- Parallel computation can be controlled with `--jobs` in `scripts/run_workflow.py`.

## Suggested citation

If you use this codebase, please cite the associated manuscript and the GEMS-GER dataset paper once the repository is public.
