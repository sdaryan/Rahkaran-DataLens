from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
import time
import jdatetime
import os
import pandas as pd
from sqlalchemy import create_engine
import shutil  # اضافه برای تغییر نام فایل

from datalens_browser import open_browser
from datalens_config import settings, https_url


def main():
    url, USERNAME, PASSWORD = settings("INVENTORY_MANAGEMENT_URL")
    entry = url
    driver, download_dir = open_browser()
    try:
        wait = WebDriverWait(driver, 5)
        driver.get(entry)
        # 🔐 Fast login
        wait.until(EC.visibility_of_element_located((By.ID, "txtUsername"))).send_keys(USERNAME)
        wait.until(EC.visibility_of_element_located((By.ID, "txtPassword"))).send_keys(PASSWORD)
        try:
            wait.until(EC.element_to_be_clickable((By.ID, "btnSubmit"))).click()
        except:
            wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@onclick=\"document.getElementById('btnSubmit').click()\"]"))).click()
        # 🕒 صبر 15 ثانیه برای لود کامل صفحه بعد از ورود
        time.sleep(15)
        wait.until(EC.url_contains("ReportViewer"))
        print("✅ Logged in and in ReportViewer.")
        for iframe in driver.find_elements(By.TAG_NAME, "iframe"):
            if "ReportViewer" in iframe.get_attribute("src"):
                driver.switch_to.frame(iframe)
                print("🧭 Switched to iframe.")
                break
        else:
            raise Exception("❌ iframe not found.")
        time.sleep(5)
        # 📅 Prepare Jalali date range
    # 📅 Prepare Jalali date range
        today = jdatetime.datetime.now()
        yesterday = today - jdatetime.timedelta(days=1)
        sixtyfour_days_ago = today - jdatetime.timedelta(days=64)
        start_date = sixtyfour_days_ago.strftime("%d%m%Y")
        end_date = yesterday.strftime("%d%m%Y")
        actions = ActionChains(driver)
        # 🗓️ Set start date
        start_field = wait.until(EC.element_to_be_clickable((By.ID, "reportViewer_GenericParameterTemplate_SgDatePicker_Sdate_MaskedTextBox")))
        driver.execute_script("arguments[0].setAttribute('dir', 'ltr')", start_field)
        actions.double_click(start_field).perform()
        start_field.send_keys(Keys.HOME)
        start_field.send_keys(start_date)
        # 🗓️ Set end date
        end_field = wait.until(EC.element_to_be_clickable((By.ID, "reportViewer_GenericParameterTemplate_SgDatePicker_Edate_MaskedTextBox")))
        driver.execute_script("arguments[0].setAttribute('dir', 'ltr')", end_field)
        actions.double_click(end_field).perform()
        end_field.send_keys(Keys.HOME)
        end_field.send_keys(end_date)
        time.sleep(2)
        # 📤 Click on 'Send'
        export_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@title='ارسال' and contains(@class, 'rtbWrap')]")))
        export_button.click()
        time.sleep(3)
        # 📁 Click on 'Export to Excel'
        excel_option = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@class='rtbWrap']//span[contains(text(),'داده ها به Excel')]")))
        excel_option.click()
        print("⏳ Waiting for Excel download...")
        time.sleep(80)  # ⏳ Adjust based on download time
        # 📂 Find latest downloaded file
        files = [os.path.join(download_dir, f) for f in os.listdir(download_dir) if f.endswith(".xls") or f.endswith(".xlsx")]
        if not files:
            raise Exception("❌ No Excel file found in download folder.")
        latest_file = max(files, key=os.path.getctime)
        print("📄 Found Excel file:", latest_file)
        # 🕒 ساخت نام جدید با تاریخ و زمان فعلی
        now = jdatetime.datetime.now()
        timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
        new_filename = f"سیستم کنترل موجودی-{timestamp}.xlsx"
        new_filepath = os.path.join(download_dir, new_filename)
        # ✏️ تغییر نام فایل
        shutil.move(latest_file, new_filepath)
        new_filepath1 = os.path.join(download_dir, "آخرین-کنترلموجودی.xlsx")
        shutil.copy2(new_filepath, new_filepath1)
        print("📦 Renamed downloaded file to:", new_filename)
        # 📊 Read Excel data
        df = pd.read_excel(new_filepath)
        # 🛢️ Save to database (RowData.db, table: InventoryManagement)
        engine = create_engine("sqlite:///RowData.db")
        df.to_sql("InventoryManagement", engine, if_exists="replace", index=False)
        print("✅ Data appended to 'InventoryManagement' table in RowData.db.")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
