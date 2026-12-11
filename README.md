# Rahkaran-DataLens

![نقشهٔ متحرک مسیر داده‌های فروش و موجودی راهکاران](docs/media/datalens.gif)

[English](README.en.md) · [ویدیوی 4K](docs/media/datalens.mp4) · [منبع انیمیشن](tools/render_hero.py) · [مجوز MIT](LICENSE)

نسخهٔ **sdaryan**، بر پایهٔ [Rahkaran_Data_crowl اثر hoseinBI](https://github.com/hoseinBI/Rahkaran_Data_crowl/tree/f3bb1ac6c39c39dfe7a93c9433f09f5f1100267d). ابزار گزارش‌گیری برای کاربری که از قبل اجازهٔ دریافت خروجی Excel از راهکاران را دارد. این پروژه SDK یا وب‌سرویس نیست؛ Chrome فرم گزارش را باز می‌کند، خروجی در SQLite ذخیره می‌شود و اسکریپت‌های گزارش‌ساز فایل PDF یا PNG می‌سازند.

## شروع بدون دسترسی به ERP

از ریشهٔ پروژه، با Python 3.11:

```sh
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

آزمون گزارش‌گیری یک پایگاه دادهٔ موقت با فروش ساختگی می‌سازد و تولید PDF را بررسی می‌کند؛ به مرورگر، رمز یا اطلاعات مشتری نیاز ندارد.

## دریافت اولین گزارش واقعی

۱. Chrome و درایور سازگار را آماده کنید. نام متغیرهای موردنیاز در [نمونهٔ تنظیمات](.env.example) آمده؛ آن‌ها را در محیط اجرای برنامه تنظیم کنید (`.env` خودکار خوانده نمی‌شود). از حساب گزارش‌خوان و نشانی HTTPS محیط آزمایشی خود استفاده کنید.

۲. برای گزارش فروش ساعتی، `RAHKARAN_USERNAME`، `RAHKARAN_PASSWORD`، `RAHKARAN_LOGIN_URL` و `HOURLY_SALE_URL` را تنظیم و از ریشهٔ پروژه اجرا کنید:

```sh
python HourlySaleScraper.py
python CashTypeSale.py
```

گام اول جدول `HourlySale` در `RowData.db` را **جایگزین** می‌کند؛ قبل از اجرا نسخهٔ پشتیبان بگیرید. گام دوم برای داده‌های روز جاری در `cashtype_reports/` گزارش می‌سازد. صادرات Excel هر اجرا در زیرپوشه‌ای مستقل از `downloads/` نگهداری می‌شود. فونت سفارشی: مسیر فایل TTF را در `DATALENS_FONT` قرار دهید.

۳. برای سایر جریان‌ها، [راهنمای اسکریپت‌ها](docs/jobs.md) را ببینید. ستون‌های فارسی، فیلترها و نگاشت شعب از نسخهٔ مبدأ مانده‌اند؛ آن‌ها را با استقرار خود تطبیق دهید. اجرای زندهٔ Selenium تأیید نشده است.

اعتبارنامه، دادهٔ عملیاتی و گزارش‌های واقعی مخزن مبدأ در این نسخه توزیع نشده‌اند. داده‌های خروجی اجرای خودتان را نیز خصوصی نگه دارید.
