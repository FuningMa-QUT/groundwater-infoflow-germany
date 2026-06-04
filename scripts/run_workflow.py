from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


SCRIPT_ORDER = [
    "build_well_list.py",
    "build_processed_dataset.py",
    "compute_information_flow.py",
    "export_summary_tables.py",
]


def run_script(script_path: Path, extra_args: list[str] | None = None) -> None:
    command = [sys.executable, str(script_path)]
    if extra_args:
        command.extend(extra_args)
    print(f"Running: {' '.join(command)}")
    subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the core groundwater information-flow workflow.")
    parser.add_argument("--resume", action="store_true", help="Resume information-flow computation from existing CSV results.")
    parser.add_argument("--jobs", type=int, default=-1, help="Parallel jobs for compute_information_flow.py")
    args = parser.parse_args()

    scripts_dir = Path(__file__).resolve().parent
    for script_name in SCRIPT_ORDER:
        extra_args: list[str] = []
        if script_name == "compute_information_flow.py":
            extra_args = ["--jobs", str(args.jobs)]
            if args.resume:
                extra_args.append("--resume")
        run_script(scripts_dir / script_name, extra_args)


if __name__ == "__main__":
    main()
