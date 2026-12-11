import os
import time
import shutil
import jdatetime
import pandas as pd
from sqlalchemy import create_engine
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from datalens_browser import open_browser
from datalens_config import settings, https_url


def main():
    url, USERNAME, PASSWORD = settings("SALE_URL")
    entry = https_url("RAHKARAN_LOGIN_URL")
    driver, download_dir = open_browser()
    try:
        wait = WebDriverWait(driver, 5)
        driver.get(entry)
        print("🔐 Logging in...")
        wait.until(EC.visibility_of_element_located((By.ID, "txtUsername"))).send_keys(USERNAME)
        wait.until(EC.visibility_of_element_located((By.ID, "txtPassword"))).send_keys(PASSWORD)
        try:
            wait.until(EC.element_to_be_clickable((By.ID, "btnSubmit"))).click()
        except:
            wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@onclick=\"document.getElementById('btnSubmit').click()\"]"))).click()
        print("✅ Login submitted.")
        time.sleep(15)
        driver.get(url)
        time.sleep(5)
        for iframe in driver.find_elements(By.TAG_NAME, "iframe"):
            if "ReportViewer" in (iframe.get_attribute("src") or ""):
                driver.switch_to.frame(iframe)
                print("🪯 Switched to iframe.")
                break
        today = jdatetime.datetime.now()
        yesterday = today - jdatetime.timedelta(days=1)
        first_day_prev_month = today.replace(day=1) - jdatetime.timedelta(days=1)
        first_day_prev_month = first_day_prev_month.replace(day=1)
        start_date = first_day_prev_month.strftime("%d%m%Y")
        end_date = yesterday.strftime("%d%m%Y")
        print(f"🗓️ Date range set: {start_date} to {end_date}")
        actions = ActionChains(driver)
        start_field = wait.until(EC.element_to_be_clickable((By.ID, "reportViewer_GenericParameterTemplate_SgDatePicker_Sdate_MaskedTextBox")))
        driver.execute_script("arguments[0].setAttribute('dir', 'ltr')", start_field)
        actions.double_click(start_field).perform()
        start_field.send_keys(Keys.HOME)
        start_field.send_keys(start_date)
        end_field = wait.until(EC.element_to_be_clickable((By.ID, "reportViewer_GenericParameterTemplate_SgDatePicker_Edate_MaskedTextBox")))
        driver.execute_script("arguments[0].setAttribute('dir', 'ltr')", end_field)
        actions.double_click(end_field).perform()
        end_field.send_keys(Keys.HOME)
        end_field.send_keys(end_date)
        time.sleep(2)
        export_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@title='ارسال' and contains(@class, 'rtbWrap')]")))
        export_button.click()
        print("📤 Export button clicked")
        time.sleep(3)
        excel_option = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@class='rtbWrap']//span[contains(text(),'داده ها به Excel')]")))
        excel_option.click()
        print("📁 Export to Excel option clicked")
        print("⏳ Waiting for Excel download...")
        time.sleep(80)
        files = [os.path.join(download_dir, f) for f in os.listdir(download_dir) if f.endswith(".xls") or f.endswith(".xlsx")]
        if not files:
            raise Exception("❌ No Excel file found in download folder.")
        latest_file = max(files, key=os.path.getctime)
        print("📄 Found Excel file:", latest_file)
        now = jdatetime.datetime.now()
        timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
        new_filename = f"فروش_{timestamp}.xlsx"
        new_filepath = os.path.join(download_dir, new_filename)
        shutil.move(latest_file, new_filepath)
        new_filename1= F"آخرین-فروش.xlsx"
        new_filepath1 = os.path.join(download_dir, new_filename1)
        shutil.copy2(new_filepath, new_filepath1)
        print("📦 File renamed to:", new_filename)
        df = pd.read_excel(new_filepath)
        print("🔍 Data loaded into DataFrame")
        engine = create_engine("sqlite:///RowData.db")
        df.to_sql("Sale", engine, if_exists="replace", index=False)
        print("✅ Data saved to SQLite table: Sale")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
