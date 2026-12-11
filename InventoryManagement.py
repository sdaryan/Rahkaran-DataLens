import pandas as pd
import sqlite3
from datetime import datetime, timedelta

# 📁 Connect to databases
source_db = sqlite3.connect("RowData.db")
mapping_db = sqlite3.connect("G&S.db")
target_db = sqlite3.connect("G&S.db")

# 🧹 Text normalization function
def clean_text(x):
    return str(x).replace('\u200c', '').replace('ي', 'ی').replace('ك', 'ک').strip()

# 1️⃣ Load inventory data
try:
    df_inv = pd.read_sql("SELECT [کد کالا], [مشخصه فنی], [موجودی], [نام انبار] FROM ProductINV", mapping_db)  # اصلاح تایپو
    print("📦 Inventory data loaded. Rows:", len(df_inv))
    df_inv['مشخصه فنی'] = df_inv['مشخصه فنی'].fillna('').astype(str)
    df_inv['نام انبار'] = df_inv['نام انبار'].apply(clean_text)
except Exception as e:
    print(f"❌ Error loading inventory data: {e}")

# 2️⃣ Load WHMapping and filter allowed warehouses
try:
    df_wh = pd.read_sql("SELECT * FROM WHMapping", mapping_db)
    first_column_name = df_wh.columns[0]
    df_wh[first_column_name] = df_wh[first_column_name].apply(clean_text)
    df_wh_filtered = df_wh[df_wh['نوع انبار'].isin(['قابل فروش', 'لایو قابل فروش'])].drop_duplicates(subset=[first_column_name])
    warehouse_to_store = dict(zip(df_wh_filtered[first_column_name], df_wh_filtered['نام فروشگاه']))
    df_inv['نام فروشگاه'] = df_inv['نام انبار'].map(warehouse_to_store).fillna('Unknown')
    df_inv = df_inv[df_inv['نام فروشگاه'] != 'Unknown']
    print("✅ Warehouse mapping applied. Rows:", len(df_inv))
except Exception as e:
    print(f"❌ Error in warehouse mapping: {e}")

# 3️⃣ Load sales data
try:
    df_sale = pd.read_sql("SELECT [کد کالا], [مقدار به واحد اصلی], [مشخصه فنی], [حوزه فروش], [فروش], [تاریخ فاکتور] FROM ProductSale", mapping_db)
    print("📊 Sales data loaded. Rows:", len(df_sale))
    df_sale['کد کالا'] = df_sale['کد کالا'].fillna('').astype(str)
    df_sale['مشخصه فنی'] = df_sale['مشخصه فنی'].fillna('').astype(str)
    df_sale['تاریخ فاکتور'] = pd.to_datetime(df_sale['تاریخ فاکتور'], errors='coerce')
    print("📅 Date conversion done. Non-null dates:", df_sale['تاریخ فاکتور'].notna().sum())
except Exception as e:
    print(f"❌ Error loading sales data: {e}")

# 4️⃣ Calculate 14-day sales
current_date = datetime(2025, 6, 10, 16, 53)  # Today's date and time: 04:53 PM +04
fourteen_days_ago = current_date - timedelta(days=14)
try:
    recent_sales = df_sale[df_sale['تاریخ فاکتور'] >= fourteen_days_ago].groupby('مشخصه فنی')['مقدار به واحد اصلی'].sum().reset_index()
    print(f"📈 Recent sales (14 days) calculated. Rows with sales: {len(recent_sales)}")
    recent_sales.rename(columns={'مقدار به واحد اصلی': 'فروش_14_روزه'}, inplace=True)
except Exception as e:
    print(f"❌ Error calculating recent sales: {e}")

# 5️⃣ Calculate daily average (integer)
try:
    recent_sales['میانگین_فروش_روزانه'] = (recent_sales['فروش_14_روزه'] / 14).astype(int)
except Exception as e:
    print(f"❌ Error calculating daily average: {e}")

# 6️⃣ Merge inventory and sales data
try:
    df_merged = df_inv.merge(recent_sales, on='مشخصه فنی', how='left')
    print(f"🔗 Merge done. Total rows: {len(df_merged)}")
    df_merged['فروش_14_روزه'] = df_merged['فروش_14_روزه'].fillna(0)
    df_merged['میانگین_فروش_روزانه'] = df_merged['میانگین_فروش_روزانه'].fillna(0).astype(int)
except Exception as e:
    print(f"❌ Error in merge: {e}")

# 7️⃣ Load Coding data for group info
try:
    df_coding = pd.read_sql("SELECT [کد کالا], [مشخصه فنی], [گروه اصلی], [گروه فرعی] FROM Coding", mapping_db)
    df_coding['کد کالا'] = df_coding['کد کالا'].fillna('').astype(str)
    df_coding['مشخصه فنی'] = df_coding['مشخصه فنی'].fillna('').astype(str)
    print("📋 Coding data loaded. Rows:", len(df_coding))
except Exception as e:
    print(f"❌ Error loading coding data: {e}")

# 8️⃣ Final merge with coding data
try:
    df_final = df_merged.merge(df_coding[['مشخصه فنی', 'گروه اصلی', 'گروه فرعی']], on='مشخصه فنی', how='left')
    print(f"🔧 Final merge done. Rows: {len(df_final)}")
except Exception as e:
    print(f"❌ Error in final merge: {e}")

# 9️⃣ Final columns
df_final = df_final[[
    'مشخصه فنی',
    'گروه اصلی',
    'گروه فرعی',
    'موجودی',
    'فروش_14_روزه',
    'میانگین_فروش_روزانه'
]]

# 🔟 Save result to target DB
try:
    df_final.to_sql("InventorySalesSummary", target_db, if_exists="replace", index=False,
                    dtype={col: "TEXT" for col in df_final.columns})
    print("✅ Table 'InventorySalesSummary' successfully created.")
except Exception as e:
    print(f"❌ Error saving to database: {e}")

# 🔚 Close connections
source_db.close()
mapping_db.close()
target_db.close()