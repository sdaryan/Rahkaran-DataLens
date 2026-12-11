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
today_jalali = jdatetime.datetime.now().strftime('%Y/%m/%d')
now_str = now.strftime('%Y-%m-%d_%H-%M')
now_display = jdatetime.datetime.now().strftime('%Y/%m/%d - %H:%M')

# 🎨 فونت فارسی
font_path = os.environ.get("DATALENS_FONT") or font_manager.findfont("DejaVu Sans")
prop = font_manager.FontProperties(fname=font_path)
reshape = lambda txt: get_display(arabic_reshaper.reshape(txt))

# 📊 خواندن داده‌ها
engine = create_engine('sqlite:///RowData.db')
df_all = pd.read_sql("SELECT * FROM HourlySale", engine)
df_all.columns = df_all.columns.str.strip()
for col in ['فروش', 'نام کالا', 'تاریخ فاکتور', 'حوزه فروش', 'فروشنده']:
    df_all[col] = df_all[col].astype(str).str.strip()

# 🏢 اصلاح نام فروشگاه‌ها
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

# ❌ حذف فروشگاه‌های خاص
df_all = df_all[~df_all['فروش'].isin(['هدیش مال', 'مرکز فروش دیجی کالا'])]

# ❌ حذف کالاهای خاص
excluded_keywords = ['موبایل', 'تبلت', 'لپ تاپ', 'خدمات', 'نرم افزار', 'نرم افزاری', 'سخت افزار','بکاپ','آپدیت', 'سخت افزاری']
df = df_all[~df_all['نام کالا'].str.contains('|'.join(excluded_keywords), na=False)]

# ❌ حذف حوزه‌های خاص
df = df[~df['حوزه فروش'].isin([
    'حوزه فروش عادی داتیس به دیجی لند',
    'حوزه فروش عادی دیجی لند به داتیس',
    'حوزه فروش عمومی داتیس به دیجی لند',
    'حوزه فروش عمومی دیجی لند به داتیس'
])]

# 📊 ساخت Pivot فروشگاه‌ها
qty = df.groupby(['تاریخ فاکتور', 'فروش'])['مقدار به واحد اصلی'].sum().reset_index()
amt = df.groupby(['تاریخ فاکتور', 'فروش'])['مبلغ خالص'].sum().reset_index()
all_stores = sorted(df['فروش'].dropna().unique().tolist())

pivot_qty = qty.pivot(index='تاریخ فاکتور', columns='فروش', values='مقدار به واحد اصلی').reindex(columns=all_stores, fill_value=0)
pivot_amt = amt.pivot(index='تاریخ فاکتور', columns='فروش', values='مبلغ خالص').reindex(columns=all_stores, fill_value=0)
pivot_qty.columns = [f"{s}_تعداد" for s in pivot_qty.columns]
pivot_amt.columns = [f"{s}_مبلغ" for s in pivot_amt.columns]

combined = pd.concat([pivot_qty, pivot_amt], axis=1).reset_index().fillna(0)
if today_jalali not in combined['تاریخ فاکتور'].values:
    row = pd.DataFrame([[today_jalali] + [0]*(combined.shape[1]-1)], columns=combined.columns)
    combined = pd.concat([combined, row], ignore_index=True)

combined = combined[combined['تاریخ فاکتور'] != 'Total']
total_row = pd.DataFrame([['Total'] + combined.iloc[:, 1:].sum().tolist()], columns=combined.columns)
combined = pd.concat([combined, total_row], ignore_index=True)

# 📊 خلاصه فروش فروشگاه‌ها
latest_df = combined[combined['تاریخ فاکتور'] == today_jalali].copy()
latest_df.drop(columns=['تاریخ فاکتور'], inplace=True)
qty_cols = [c for c in latest_df.columns if c.endswith('_تعداد')]
amt_cols = [c for c in latest_df.columns if c.endswith('_مبلغ')]
stores = [c.replace('_تعداد', '') for c in qty_cols]

summary = pd.DataFrame({
    'فروشگاه': stores,
    'تعداد': [f"{int(latest_df[f'{s}_تعداد'].values[0]):,}" for s in stores],
    'مبلغ': [f"{int(latest_df[f'{s}_مبلغ'].values[0]):,}" for s in stores]
})
summary.loc[len(summary)] = [
    'مجموع',
    f"{summary['تعداد'].str.replace(',', '').astype(int).sum():,}",
    f"{summary['مبلغ'].str.replace(',', '').astype(int).sum():,}"
]
summary['تعداد'] = summary['تعداد'].apply(lambda x: get_display(arabic_reshaper.reshape(x.translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')))))
summary['مبلغ'] = summary['مبلغ'].apply(lambda x: get_display(arabic_reshaper.reshape(x.translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')))))
summary['فروشگاه'] = summary['فروشگاه'].apply(lambda x: get_display(arabic_reshaper.reshape(x)))
summary = summary[['مبلغ', 'تعداد', 'فروشگاه']]

# 📊 خلاصه فروشنده‌ها با فروشگاه
df_today = df[df['تاریخ فاکتور'] == today_jalali]
if df_today.empty:
    seller_group = pd.DataFrame(columns=['فروشنده', 'فروش', 'مقدار به واحد اصلی', 'مبلغ خالص'])
else:
    seller_group = df_today.groupby(['فروشنده', 'فروش']).agg({
        'مقدار به واحد اصلی': 'sum',
        'مبلغ خالص': 'sum'
    }).reset_index()

seller_group['نمایش'] = seller_group.apply(lambda row: f"{row['فروشنده']} ({row['فروش']})", axis=1)

total_row = pd.DataFrame([{
    'نمایش': 'مجموع',
    'مقدار به واحد اصلی': seller_group['مقدار به واحد اصلی'].sum(),
    'مبلغ خالص': seller_group['مبلغ خالص'].sum()
}])
seller_group = pd.concat([seller_group[['نمایش', 'مقدار به واحد اصلی', 'مبلغ خالص']], total_row], ignore_index=True)

seller_group = seller_group.sort_values('مبلغ خالص', ascending=False)
total_row = seller_group[seller_group['نمایش'] == 'مجموع']
seller_group = seller_group[seller_group['نمایش'] != 'مجموع']
seller_group = pd.concat([seller_group, total_row], ignore_index=True)

to_fa = lambda x: get_display(arabic_reshaper.reshape(f"{int(x):,}".translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))))
seller_group['مقدار'] = seller_group['مقدار به واحد اصلی'].apply(to_fa)
seller_group['مبلغ'] = seller_group['مبلغ خالص'].apply(to_fa)
seller_group['نمایش'] = seller_group['نمایش'].apply(lambda x: reshape(x))
seller_summary = seller_group[['مبلغ', 'مقدار', 'نمایش']]

# 📁 ذخیره و ترسیم
output_dir = os.path.join(os.getcwd(), "filtered_reports")
os.makedirs(output_dir, exist_ok=True)
filename_base = f"گزارش فروش جانبی-{now_str}"
png1 = os.path.join(output_dir, f"{filename_base}.png")
png2 = os.path.join(output_dir, f"{filename_base}-sellers.png")

# جدول فروشگاه
fig1, ax1 = plt.subplots(figsize=(10, 1 + 0.6 * len(summary)))
ax1.axis('off')
plt.text(0.02, 1.05, reshape("گزارش فروش جانبی - فروشگاه‌ها"), fontsize=15, fontweight='bold', ha='left', fontproperties=prop)
plt.text(0.98, 1.05, reshape(now_display), fontsize=12, ha='right', fontproperties=prop)
table1 = ax1.table(cellText=summary.values, colLabels=[reshape(c) for c in summary.columns], cellLoc='center', colLoc='center', loc='center')
table1.auto_set_font_size(False)
table1.set_fontsize(13)
table1.scale(1, 1.5)
for (r, c), cell in table1.get_celld().items():
    cell.set_text_props(fontproperties=prop)
    if r == 0:
        cell.set_facecolor("#520202")
        cell.set_text_props(color='white', weight='bold', fontproperties=prop)
fig1.savefig(png1, bbox_inches='tight')
plt.close(fig1)

# جدول فروشنده
fig2, ax2 = plt.subplots(figsize=(10, 1 + 0.6 * len(seller_summary)))
ax2.axis('off')
plt.text(0.02, 1.05, reshape("گزارش فروش جانبی - فروشنده‌ها"), fontsize=15, fontweight='bold', ha='left', fontproperties=prop)
plt.text(0.98, 1.05, reshape(now_display), fontsize=12, ha='right', fontproperties=prop)
table2 = ax2.table(cellText=seller_summary.values, colLabels=[reshape(c) for c in seller_summary.columns], cellLoc='center', colLoc='center', loc='center')
table2.auto_set_font_size(False)
table2.set_fontsize(13)
table2.scale(1, 1.5)
for (r, c), cell in table2.get_celld().items():
    cell.set_text_props(fontproperties=prop)
    if r == 0:
        cell.set_facecolor("#4a0b0b")
        cell.set_text_props(color='white', weight='bold', fontproperties=prop)
fig2.savefig(png2, bbox_inches='tight')
plt.close(fig2)

# نسخه آخر
# shutil.copy(png1, os.path.join(output_dir, "latest-filtered.png"))
# shutil.copy(png2, os.path.join(output_dir, "latest-filtered-sellers.png"))

# PDF مشترک
pdf_path = os.path.join(output_dir, "latest-filtered.pdf")
with PdfPages(pdf_path) as pdf:
    pdf.savefig(fig1)
    pdf.savefig(fig2)

# print("📄 فایل PDF نهایی با نام latest-filtered-pdf.pdf ذخیره شد.")
print("✅ گزارش‌ها با موفقیت تولید و ذخیره شدند.")
