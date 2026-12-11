import subprocess
import sys
import os
import time

def run_all_scripts():
    python_exec = sys.executable  # مسیر دقیق به پایتون فعال در venv
    start_time = time.time()

    try:
        print(">>> Running HourlySaleScraper.py ...")
        subprocess.run([python_exec, "HourlySaleScraper.py"], check=True)

        print(">>> Running CombinedSale.py ...")
        subprocess.run([python_exec, "CombinedSale.py"], check=True)

        print(">>> Running FilteredGeneralSale.py ...")
        subprocess.run([python_exec, "FilteredGeneralSale.py"], check=True)

        print(">>> Running CashTypeSale.py ...")
        subprocess.run([python_exec, "CashTypeSale.py"], check=True)
        
        print("✅ All scripts ran successfully.")

    except subprocess.CalledProcessError as e:
        print(f"❌ Error occurred while running script: {e}")

    end_time = time.time()
    elapsed = end_time - start_time
    minutes = int(elapsed // 60)
    seconds = int(elapsed % 60)
    print(f"\n⏱ Total execution time: {minutes} min {seconds} sec")

if __name__ == "__main__":
    run_all_scripts()
