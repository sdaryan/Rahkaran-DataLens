import os
import shutil
import time
import jdatetime
import pandas as pd
import sqlite3
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from datalens_browser import open_browser
from datalens_config import settings, https_url


def main():
    url, USERNAME, PASSWORD = settings("TRANSFER_URL")
    entry = url
    driver, download_dir = open_browser()
    try:
        wait = WebDriverWait(driver, 15)
        driver.get(entry)
        actions = ActionChains(driver)
        wait.until(EC.presence_of_element_located((By.ID, "txtUsername"))).send_keys(USERNAME)
        wait.until(EC.presence_of_element_located((By.ID, "txtPassword"))).send_keys(PASSWORD)
        try:
            wait.until(EC.element_to_be_clickable((By.ID, "btnSubmit"))).click()
        except:
            wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@onclick=\"document.getElementById('btnSubmit').click()\"]"))).click()
        print("✅ Logged in.")
        time.sleep(15)
        if "Review.aspx" not in driver.current_url:
            raise Exception("❌ Not redirected to report page.")
        for iframe in driver.find_elements(By.TAG_NAME, "iframe"):
            if "Review" in iframe.get_attribute("src"):
                driver.switch_to.frame(iframe)
                break
        else:
            raise Exception("❌ iframe not found.")
        time.sleep(3)
        doc_type = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[.//span[normalize-space()='نوع سند']]")))
        driver.execute_script("arguments[0].scrollIntoView(true);", doc_type)
        time.sleep(1)
        doc_type.click()
        time.sleep(5)
        transfer = wait.until(EC.presence_of_element_located((By.XPATH, "//td[normalize-space()='انتقال بین انبار']")))
        driver.execute_script("arguments[0].scrollIntoView(true);", transfer)
        actions.double_click(transfer).perform()
        time.sleep(5)
        doc_items = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[.//span[normalize-space()='اقلام اسناد']]")))
        driver.execute_script("arguments[0].scrollIntoView(true);", doc_items)
        time.sleep(1)
        doc_items.click()
        time.sleep(5)
        filter_icon = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@title='نمایش فیلتر( Ctrl+F)']")))
        driver.execute_script("arguments[0].scrollIntoView(true);", filter_icon)
        time.sleep(1)
        filter_icon.click()
        time.sleep(2)
        input_box = wait.until(EC.presence_of_element_located((By.ID, "sheetViewer10_Grid_MasterTableView_ctl02_ctl02_SgTextBox_Name")))
        input_box.clear()
        input_box.send_keys("رسید")
        input_box.send_keys(Keys.ENTER)
        time.sleep(5)
        export_excel = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@title='ارسال به Excel']")))
        driver.execute_script("arguments[0].scrollIntoView(true);", export_excel)
        time.sleep(1)
        export_excel.click()
        print("📤 Exporting to Excel...")
        time.sleep(60)
        downloaded_files = [os.path.join(download_dir, f) for f in os.listdir(download_dir)
                            if f.endswith(".xls") or f.endswith(".xlsx")]
        if not downloaded_files:
            raise Exception("❌ No Excel file found.")
        new_download = max(downloaded_files, key=os.path.getctime)
        now = jdatetime.datetime.now()
        timestamp = now.strftime("%H-%M_%Y-%m-%d")
        dated_filename = f"انتقال-{timestamp}.xlsx"
        latest_filename = "آخرین-انتقال.xlsx"
        dated_path = os.path.join(download_dir, dated_filename)
        latest_path = os.path.join(download_dir, latest_filename)
        shutil.copy2(new_download, dated_path)
        shutil.copy2(new_download, latest_path)
        os.remove(new_download)
        print(f"✅ File saved as:\n - {dated_filename}\n - {latest_filename}")
        df = pd.read_excel(dated_path)
        conn = sqlite3.connect("RowData.db")
        df.to_sql("Transfer", conn, if_exists="replace", index=False)
        conn.close()
        print("📦 Data saved to Transfer table in RowData.db")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
