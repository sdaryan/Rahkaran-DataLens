# 📦 گزارش نهایی فروش شامل ۶ خروجی: نقدی/غیرنقدی، جانبی، موبایل، فروشنده‌ها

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

# 🗓️ زمان
now = datetime.now()
now_jalali = jdatetime.datetime.now()
today_jalali = now_jalali.strftime('%Y/%m/%d')
now_str = now.strftime('%Y-%m-%d_%H-%M')
now_display = now_jalali.strftime('%Y/%m/%d - %H:%M')

# 🎨 فونت
font_path = os.environ.get("DATALENS_FONT") or font_manager.findfont("DejaVu Sans")
prop = font_manager.FontProperties(fname=font_path)
reshape = lambda txt: get_display(arabic_reshaper.reshape(txt))

# 📥 داده‌ها
engine = create_engine('sqlite:///RowData.db')
df = pd.read_sql("SELECT * FROM HourlySale", engine)
for col in ['فروش', 'نام کالا', 'تاریخ فاکتور', 'حوزه فروش', 'فروشنده']:
    df[col] = df[col].astype(str).str.strip()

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
df['فروش'] = df['فروش'].replace(store_map)
df = df[~df['فروش'].isin(['هدیش مال', 'مرکز فروش دیجی کالا'])]
df_today = df[df['تاریخ فاکتور'] == today_jalali].copy()

# گزارش نقدی و غیرنقدی
summary = None
if not df_today.empty:
    df_today['PaymentType'] = df_today['حوزه فروش'].apply(lambda x: 'Cash' if 'خرده' in x else 'Non-Cash')
    qty = df_today.groupby(['فروش', 'PaymentType'])['مقدار به واحد اصلی'].sum().unstack(fill_value=0)
    amt = df_today.groupby(['فروش', 'PaymentType'])['مبلغ خالص'].sum().unstack(fill_value=0)
    stores = qty.index.tolist()
    summary = pd.DataFrame({
        'فروشگاه': stores,
        'تعداد نقدی': [qty.loc[s].get('Cash', 0) for s in stores],
        'تعداد غیرنقدی': [qty.loc[s].get('Non-Cash', 0) for s in stores],
        'مبلغ نقدی': [amt.loc[s].get('Cash', 0) for s in stores],
        'مبلغ غیرنقدی': [amt.loc[s].get('Non-Cash', 0) for s in stores]
    })
    summary['جمع مبلغ'] = summary['مبلغ غیرنقدی'] + summary['مبلغ نقدی']
    summary.loc[len(summary)] = [
        'مجموع',
        summary['تعداد نقدی'].sum(),
        summary['تعداد غیرنقدی'].sum(),
        summary['مبلغ نقدی'].sum(),
        summary['مبلغ غیرنقدی'].sum(),
        summary['جمع مبلغ'].sum()
    ]

# ----------------- Top 10 جانبی -----------------
excluded_keywords = ['موبایل', 'تبلت', 'لپ تاپ', 'خدمات', 'نرم افزار', 'نرم افزاری', 'سخت افزار','بکاپ','آپدیت', 'سخت افزاری']
df_acc = df_today[~df_today['نام کالا'].str.contains('|'.join(excluded_keywords), na=False)]
group_acc = df_acc.groupby('نام کالا').agg({'مقدار به واحد اصلی': 'sum', 'مبلغ خالص': 'sum'})
top_acc = group_acc.sort_values('مقدار به واحد اصلی', ascending=False).head(10).reset_index()

# ----------------- Top 10 موبایل -----------------
patterns = ['موبایل', 'تبلت', 'لپ تاپ']
df_mob = df_today[df_today['نام کالا'].str.contains('|'.join(patterns), na=False)]
group_mob = df_mob.groupby('نام کالا').agg({'مقدار به واحد اصلی': 'sum', 'مبلغ خالص': 'sum'})
top_mob = group_mob.sort_values('مقدار به واحد اصلی', ascending=False).head(10).reset_index()

# ----------------- Top 10 فروشنده -----------------
group_seller = df_today.groupby(['فروشنده', 'فروش']).agg({'مقدار به واحد اصلی': 'sum', 'مبلغ خالص': 'sum'}).reset_index()
group_seller['نام'] = group_seller['فروشنده'] + ' (' + group_seller['فروش'] + ')'
top_seller = group_seller.sort_values('مبلغ خالص', ascending=False).head(10)
top_seller = top_seller.rename(columns={
    'مقدار به واحد اصلی': 'تعداد',
    'مبلغ خالص': 'مبلغ'
})[['نام', 'تعداد', 'مبلغ']]

# ----------------- رسم جدول‌ها -----------------
def render_table(df, title, color, col_widths=None):
    for col in df.columns:
        if col != 'نام':
            df[col] = df[col].apply(lambda x: reshape(f"{int(float(str(x).replace(',', ''))):,}".translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))) if str(x).replace(',', '').replace('.', '').isdigit() else reshape(str(x)))
        else:
            df[col] = df[col].apply(lambda x: reshape(str(x)))
    df_disp = df.iloc[:, ::-1]

    if col_widths is None:
        n_cols = len(df_disp.columns)
        if n_cols == 6:
            col_widths = [0.15, 0.15, 0.15, 0.15, 0.2, 0.2]
        elif n_cols == 5:
            col_widths = [0.2, 0.15, 0.15, 0.15, 0.35]
        elif n_cols == 4:
            col_widths = [0.2, 0.2, 0.2, 0.4]
        elif n_cols == 3:
            col_widths = [0.2, 0.2, 0.6]
        else:
            default_width = 1.0 / n_cols
            col_widths = [default_width] * n_cols

    fig, ax = plt.subplots(figsize=(11, 1 + 0.5 * len(df_disp)))
    ax.axis('off')
    plt.text(0.02, 1.05, reshape(title), fontsize=15, fontweight='bold', ha='left', fontproperties=prop)
    plt.text(0.98, 1.05, reshape(now_display), fontsize=12, ha='right', fontproperties=prop)
    table = ax.table(cellText=df_disp.values, colLabels=[reshape(c) for c in df_disp.columns], cellLoc='center', colLoc='center', loc='center', colWidths=col_widths)
    table.auto_set_font_size(False)
    table.set_fontsize(13)
    table.scale(1, 1.4)
    for (r, c), cell in table.get_celld().items():
        cell.set_text_props(fontproperties=prop)
        if r == 0:
            cell.set_facecolor(color)
            cell.set_text_props(color='white', weight='bold', fontproperties=prop)
    return fig

# 📁 ذخیره در PDF
output_dir = os.path.join(os.getcwd(), "cashtype_reports")
os.makedirs(output_dir, exist_ok=True)
base = f"گزارش فروش-{now_str}"
pdf_path = os.path.join(output_dir, f"{base}.pdf")

fig_acc = render_table(top_acc.rename(columns={'نام کالا': 'نام', 'مقدار به واحد اصلی': 'تعداد', 'مبلغ خالص': 'مبلغ'}), "۱۰ کالای پرفروش جانبی", "#7f0000")
fig_mob = render_table(top_mob.rename(columns={'نام کالا': 'نام', 'مقدار به واحد اصلی': 'تعداد', 'مبلغ خالص': 'مبلغ'}), "۱۰ کالای پرفروش موبایل", "#004d7a")
fig_seller = render_table(top_seller, "۱۰ فروشنده برتر", "#1a4301")
fig_cash = render_table(summary, "فروش کلی نقدی و غیرنقدی", "#554F01")

with PdfPages(pdf_path) as pdf:
    pdf.savefig(fig_cash)
    pdf.savefig(fig_acc)
    pdf.savefig(fig_mob)
    pdf.savefig(fig_seller)
    plt.close('all')

print(f"📄 فایل گزارش PDF ذخیره شد: {pdf_path}")
