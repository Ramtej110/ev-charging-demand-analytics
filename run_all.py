import subprocess
import sys

from config import BASE

SCRIPTS = ["01_generate_data.py", "02_clean_data.py", "03_run_sql.py", "04_forecast_model.py"]


def main():
    for script in SCRIPTS:
        print(f"\n>>> {script}")
        subprocess.run([sys.executable, str(BASE / script)], check=True, cwd=BASE)
    print("\nDone. See the data and powerbi_exports folders.")


if __name__ == "__main__":
    main()
