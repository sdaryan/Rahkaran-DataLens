from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import pandas as pd
import sqlite3
import shutil
import jdatetime
from datalens_browser import open_browser
from datalens_config import settings, https_url


def main():
    url, USERNAME, PASSWORD = settings("INVENTORY_URL")
    entry = https_url("RAHKARAN_LOGIN_URL")
    driver, download_dir = open_browser()
    try:
        wait = WebDriverWait(driver, 5)
        driver.get(entry)
        wait.until(EC.presence_of_element_located((By.ID, "txtUsername"))).send_keys(USERNAME)
        wait.until(EC.presence_of_element_located((By.ID, "txtPassword"))).send_keys(PASSWORD)
        try:
            wait.until(EC.element_to_be_clickable((By.ID, "btnSubmit"))).click()
        except:
            wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@onclick=\"document.getElementById('btnSubmit').click()\"]"))).click()
        print("✅ Login submitted.")
        time.sleep(15)
        driver.get(url)
        print("📄 Report page loaded.")
        time.sleep(2)
        for iframe in driver.find_elements(By.TAG_NAME, "iframe"):
            if "ReportViewer" in (iframe.get_attribute("src") or ""):
                driver.switch_to.frame(iframe)
                print("🧭 Switched to iframe.")
                break
        export_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//img[@alt='ارسال']/ancestor::a")))
        export_button.click()
        print("📤 'Export' button clicked.")
        time.sleep(2)
        export_excel = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[text()='داده ها به Excel']")))
        export_excel.click()
        print("📁 'Data to Excel' option clicked.")
        print("⏳ Waiting 100 seconds for file to download...")
        time.sleep(100)
        excel_files = [
            f for f in os.listdir(download_dir)
            if (f.endswith(".xlsx") or f.endswith(".xls")) and not f.startswith("~$")
        ]
        if not excel_files:
            raise Exception("❌ No valid Excel file found!")
        latest_file = max(
            [os.path.join(download_dir, f) for f in excel_files],
            key=os.path.getctime
        )
        print(f"📂 Downloaded file: {latest_file}")
        now = jdatetime.datetime.now()
        timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
        dated_filename = f"موجودی_{timestamp}.xlsx"
        fixed_filename = "آخرین-موجودی.xlsx"
        dated_filepath = os.path.join(download_dir, dated_filename)
        fixed_filepath = os.path.join(download_dir, fixed_filename)
        shutil.copy2(latest_file, dated_filepath)
        shutil.copy2(latest_file, fixed_filepath)
        os.remove(latest_file)
        print("✅ Files saved as:")
        print(" -", dated_filename)
        print(" - آخرین-گزارش-موجودی.xlsx")
        df = pd.read_excel(dated_filepath)
        print("📄 Excel read successfully.")
        conn = sqlite3.connect("RowData.db")
        df.to_sql("Inventory", conn, if_exists="replace", index=False)
        conn.close()
        print("✅ Data saved to Inventory table in RowData.db.")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
