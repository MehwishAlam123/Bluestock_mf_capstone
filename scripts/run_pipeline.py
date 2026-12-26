"""Run the whole Bluestock pipeline: ETL, then metrics. Usage: python run_pipeline.py [--fetch-live]"""
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


def run_stage(name):
    """Run one script from this folder; stop the whole pipeline if it fails."""
    print("=" * 60)
    print("STAGE:", name)
    print("=" * 60)
    started = time.time()
    result = subprocess.run([sys.executable, str(SCRIPTS / name)])
    if result.returncode != 0:
        print("\nPipeline stopped: " + name + " failed (exit code " + str(result.returncode) + ").")
        sys.exit(result.returncode)
    print("Finished " + name + " in " + str(round(time.time() - started, 1)) + " seconds\n")


def main():
    stages = ["etl_pipeline.py", "compute_metrics.py"]
    if "--fetch-live" in sys.argv:
        stages.insert(0, "live_nav_fetch.py")
    for stage in stages:
        run_stage(stage)
    print("Pipeline complete. Open dashboard/bluestock_mf_dashboard.pbix and click Refresh.")


if __name__ == "__main__":
    main()
