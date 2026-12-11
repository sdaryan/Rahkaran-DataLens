import subprocess
import sys
import os

def run_all_scripts():
    python_exec = sys.executable  # مسیر دقیق به پایتون فعال در venv
    try:
        print("🚀 Running SaleScraper.py ...")
        subprocess.run([python_exec, "SaleScraper.py"], check=True)

        print("🚀 Running InventoryScraper.py ...")
        subprocess.run([python_exec, "InventoryScraper.py"], check=True)

        print("🚀 Running TransferScraper.py ...")
        subprocess.run([python_exec, "TransferScraper.py"], check=True)

        print("🚀 Running PurchaseScraper.py ...")
        subprocess.run([python_exec, "PurchaseScraper.py"], check=True)
        
        print("✅ All scripts ran successfully.")
    
    except subprocess.CalledProcessError as e:
        print(f"❌ Error occurred while running script: {e}")

if __name__ == "__main__":
    run_all_scripts()
