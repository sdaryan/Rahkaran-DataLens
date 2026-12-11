import pandas as pd
import jdatetime
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
from matplotlib import font_manager
from datetime import datetime
import os
import shutil
import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib.backends.backend_pdf import PdfPages

# 🗓️ زمان و تاریخ
now = datetime.now()
now_jalali = jdatetime.datetime.now()
today_jalali = now_jalali.strftime('%Y/%m/%d')
now_str = now.strftime('%Y-%m-%d_%H-%M')
now_display = now_jalali.strftime('%Y/%m/%d - %H:%M')

# 🎨 تنظیم فونت
font_path = os.environ.get("DATALENS_FONT") or font_manager.findfont("DejaVu Sans")
prop = font_manager.FontProperties(fname=font_path)
reshape = lambda txt: get_display(arabic_reshaper.reshape(txt))

# 📥 بارگذاری داده‌ها
engine = create_engine('sqlite:///RowData.db')
df_all = pd.read_sql("SELECT * FROM HourlySale", engine)
for col in ['فروش', 'نام کالا', 'تاریخ فاکتور', 'حوزه فروش', 'فروشنده']:
    df_all[col] = df_all[col].astype(str).str.strip()

# 🏬 اصلاح فروشگاه
store_map = {
    'مرکز فروش اپل': 'اپل چارسو',
    'مرکز فروش دیجی لند آنلاین': 'سایت',
    'مرکز فروش دیجی لند شعبه بازار موبایل': 'بازار موبایل',
    'مرکز فروش دیجی لند شعبه سانا': 'سانا',
    'مرکز فروش دیجی لند شعبه علاالدین': 'علاالدین',
    'مرکز فروش دیجی لند شعبه هدیش مال': 'هدیش مال',
    'مرکز فروش دیجی لند شعبه چارسو': 'دیجی لند چارسو',
    'مرکز فروش دیجی لند صادقیه': 'صادقیه',
    'مرکز فروش سامسونگ': 'سامسونگ چارسو'
}
df_all['فروش'] = df_all['فروش'].replace(store_map)

df_all = df_all[~df_all['فروش'].isin(['هدیش مال', 'مرکز فروش دیجی کالا'])]


# ❌ حذف حوزه‌های خاص
excluded_domains = [
    'حوزه فروش عادی داتیس به دیجی لند',
    'حوزه فروش عادی دیجی لند به داتیس',
    'حوزه فروش عمومی داتیس به دیجی لند',
    'حوزه فروش عمومی دیجی لند به داتیس'
]
df_all = df_all[~df_all['حوزه فروش'].isin(excluded_domains)]

# 📊 فقط موبایل، تبلت، لپ تاپ
patterns = ['موبایل', 'تبلت', 'لپ تاپ']
df_filtered = df_all[df_all['نام کالا'].str.contains('|'.join(patterns), na=False)]

# 📊 گروه‌بندی برای pivot
group_qty = df_filtered.groupby(['تاریخ فاکتور', 'فروش'])['مقدار به واحد اصلی'].sum().reset_index()
group_amt = df_filtered.groupby(['تاریخ فاکتور', 'فروش'])['مبلغ خالص'].sum().reset_index()
all_stores = sorted(df_filtered['فروش'].dropna().unique().tolist())

pivot_qty = group_qty.pivot(index='تاریخ فاکتور', columns='فروش', values='مقدار به واحد اصلی').reindex(columns=all_stores, fill_value=0)
pivot_amt = group_amt.pivot(index='تاریخ فاکتور', columns='فروش', values='مبلغ خالص').reindex(columns=all_stores, fill_value=0)

pivot_qty.columns = [f"{s}_تعداد" for s in pivot_qty.columns]
pivot_amt.columns = [f"{s}_مبلغ" for s in pivot_amt.columns]
combined = pd.concat([pivot_qty, pivot_amt], axis=1).reset_index().fillna(0)

# افزودن امروز اگر نبود
if today_jalali not in combined['تاریخ فاکتور'].values:
    combined = pd.concat([combined, pd.DataFrame([[today_jalali] + [0]*(combined.shape[1]-1)], columns=combined.columns)], ignore_index=True)

# حذف و افزودن Total
combined = combined[combined['تاریخ فاکتور'] != 'Total']
total_row = pd.DataFrame([['Total'] + combined.iloc[:, 1:].sum().tolist()], columns=combined.columns)
combined = pd.concat([combined, total_row], ignore_index=True)

# ⏺ ذخیره در دیتابیس دیگر
target_engine = create_engine('sqlite:///RealtimeSales.db')
combined.to_sql("CombinedSale", target_engine, if_exists='replace', index=False)

# 📁 مسیر خروجی
output_dir = os.path.join(os.getcwd(), "combined_reports")
os.makedirs(output_dir, exist_ok=True)
base = f"گزارش فروش موبایل، تبلت، لپتاپ-{now_str}"
path_combined = os.path.join(output_dir, f"{base}.png")
path_sellers = os.path.join(output_dir, f"{base}-sellers.png")

# ----------------- خلاصه فروشگاه‌ها -----------------
df_today = combined[combined['تاریخ فاکتور'] == today_jalali].copy()
df_today.drop(columns=['تاریخ فاکتور'], inplace=True)

qty_cols = [c for c in df_today.columns if c.endswith('_تعداد')]
amt_cols = [c for c in df_today.columns if c.endswith('_مبلغ')]
stores = [c.replace('_تعداد', '') for c in qty_cols]

summary = pd.DataFrame({
    reshape('فروش ریالی'): [f"{int(df_today[f'{s}_مبلغ'].values[0]):,}" for s in stores],
    reshape('فروش تعدادی'): [f"{int(df_today[f'{s}_تعداد'].values[0]):,}" for s in stores],
    reshape('فروشگاه'): [reshape(s) for s in stores]
})
summary.loc[len(summary)] = [
    f"{summary.iloc[:,0].str.replace(',', '').astype(int).sum():,}",
    f"{summary.iloc[:,1].str.replace(',', '').astype(int).sum():,}",
    reshape('مجموع')
]
summary.iloc[:, 0] = summary.iloc[:, 0].apply(lambda x: get_display(arabic_reshaper.reshape(x.translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')))))
summary.iloc[:, 1] = summary.iloc[:, 1].apply(lambda x: get_display(arabic_reshaper.reshape(x.translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')))))

fig1, ax1 = plt.subplots(figsize=(10, 1 + 0.6 * len(summary)))
ax1.axis('off')
plt.text(0.02, 1.05, reshape("فروش موبایل، تبلت، لپتاپ"), fontsize=15, fontweight='bold', ha='left', fontproperties=prop)
plt.text(0.98, 1.05, reshape(now_display), fontsize=12, ha='right', fontproperties=prop)
table1 = ax1.table(cellText=summary.values, colLabels=summary.columns, cellLoc='center', colLoc='center', loc='center')
table1.auto_set_font_size(False)
table1.set_fontsize(13)
table1.scale(1, 1.5)
for (r, c), cell in table1.get_celld().items():
    cell.set_text_props(fontproperties=prop)
    if r == 0:
        cell.set_facecolor("#053563")
        cell.set_text_props(color='white', weight='bold', fontproperties=prop)
fig1.savefig(path_combined, bbox_inches='tight')

# ----------------- خلاصه فروشنده‌ها -----------------
df_valid = df_all[df_all['نام کالا'].str.contains('|'.join(patterns), na=False)]
df_seller_today = df_valid[df_valid['تاریخ فاکتور'] == today_jalali]

if df_seller_today.empty:
    seller_group = pd.DataFrame(columns=['فروشنده', 'فروش', 'مقدار به واحد اصلی', 'مبلغ خالص'])
else:
    seller_group = df_seller_today.groupby(['فروشنده', 'فروش']).agg({
        'مقدار به واحد اصلی': 'sum',
        'مبلغ خالص': 'sum'
    }).reset_index()

# 🧾 ساخت ستون ترکیبی: فروشنده + فروشگاه
seller_group['فروشنده'] = seller_group.apply(lambda row: f"{row['فروشنده']} ({row['فروش']})", axis=1)

# افزودن مجموع
total_row = pd.DataFrame([{
    'فروشنده': 'مجموع',
    'مقدار به واحد اصلی': seller_group['مقدار به واحد اصلی'].sum(),
    'مبلغ خالص': seller_group['مبلغ خالص'].sum()
}])
seller_group = pd.concat([seller_group[['فروشنده', 'مقدار به واحد اصلی', 'مبلغ خالص']], total_row], ignore_index=True)

# مرتب‌سازی و انتقال مجموع به انتها
seller_group = seller_group.sort_values('مبلغ خالص', ascending=False)
total_row = seller_group[seller_group['فروشنده'] == 'مجموع']
seller_group = seller_group[seller_group['فروشنده'] != 'مجموع']
seller_group = pd.concat([seller_group, total_row], ignore_index=True)

# تبدیل اعداد
to_fa = lambda x: get_display(arabic_reshaper.reshape(f"{int(x):,}".translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))))
seller_group['مقدار'] = seller_group['مقدار به واحد اصلی'].apply(to_fa)
seller_group['مبلغ'] = seller_group['مبلغ خالص'].apply(to_fa)
seller_group['فروشنده'] = seller_group['فروشنده'].apply(lambda x: reshape(x))
seller_summary = seller_group[['مبلغ', 'مقدار', 'فروشنده']]

# رسم جدول
fig2, ax2 = plt.subplots(figsize=(10, 1 + 0.5 * len(seller_summary)))
ax2.axis('off')
plt.text(0.02, 1.05, reshape("فروش تفکیکی بر اساس فروشنده (موبایل، تبلت، لپتاپ)"), fontsize=15, fontweight='bold', ha='left', fontproperties=prop)
plt.text(0.98, 1.05, reshape(now_display), fontsize=12, ha='right', fontproperties=prop)
headers = [reshape(c) for c in seller_summary.columns]
table2 = ax2.table(cellText=seller_summary.values, colLabels=headers, cellLoc='center', colLoc='center', loc='center')
table2.auto_set_font_size(False)
table2.set_fontsize(13)
table2.scale(1, 1.4)
for (r, c), cell in table2.get_celld().items():
    cell.set_text_props(fontproperties=prop)
    if r == 0:
        cell.set_facecolor("#1e3a5f")
        cell.set_text_props(color='white', weight='bold', fontproperties=prop)
fig2.savefig(path_sellers, bbox_inches='tight')

# 🖼️ ذخیره نسخه آخر
# shutil.copy(path_combined, os.path.join(output_dir, "latest-combined.png"))
# shutil.copy(path_sellers, os.path.join(output_dir, "latest-combined-sellers.png"))

# 📄 ساخت فایل PDF ترکیبی
pdf_path = os.path.join(output_dir, "latest-combined.pdf")
with PdfPages(pdf_path) as pdf:
    pdf.savefig(fig1)
    pdf.savefig(fig2)

print("✅ همه فایل‌ها با موفقیت ذخیره شدند.")
