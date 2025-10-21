import os
import pandas as pd
from sqlalchemy import create_engine, event
import urllib
import pyodbc
from tqdm import tqdm
import time

# =============================
# 1️⃣  Folder Path
# =============================
# 📁 Change this to the folder where your Excel/CSV files are located
folder_path = r"D:\DataFiles"  

# =============================
# 2️⃣  SQL Server info
# =============================
# 🧱 Update these values to match your environment
server = r"localhost\SQLEXPRESS"
database = "MyDatabase"

# =============================
# 3️⃣  Create Database if not exists (with autocommit)
# =============================
conn_str = (
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={server};"
    "DATABASE=master;"
    "Trusted_Connection=yes;"
    "Encrypt=no;"
)
with pyodbc.connect(conn_str, autocommit=True) as conn:
    cursor = conn.cursor()
    cursor.execute(f"SELECT name FROM sys.databases WHERE name = '{database}'")
    result = cursor.fetchone()
    if not result:
        print(f"🧱 Creating database '{database}' ...")
        cursor.execute(f"CREATE DATABASE [{database}]")
        print(f"✅ Database '{database}' created successfully.")
    else:
        print(f"✅ Database '{database}' already exists.")

# =============================
# 4️⃣  Connect to target DB
# =============================
db_params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Trusted_Connection=yes;"
    "Encrypt=no;"
)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={db_params}")

@event.listens_for(engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, params, context, executemany):
    if executemany:
        cursor.fast_executemany = True

# =============================
# 5️⃣  Detect all Excel/CSV files
# =============================
files = [f for f in os.listdir(folder_path) if f.lower().endswith((".xlsx", ".csv"))]

if not files:
    print("⚠️ No Excel or CSV files found in the folder.")
    exit()

# =============================
# 6️⃣  Upload each file with LIVE progress
# =============================
print("\n⏳ Uploading data to SQL Server...\n")

for file in files:
    file_path = os.path.join(folder_path, file)
    table_name = os.path.splitext(file)[0]

    # Read file depending on type
    if file.lower().endswith(".xlsx"):
        df = pd.read_excel(file_path)
    else:
        df = pd.read_csv(file_path)

    total_rows = len(df)
    if total_rows == 0:
        print(f"⚠️ Skipping {file} (empty file).")
        continue

    print(f"📂 Uploading '{file}' ({total_rows:,} rows) into table '{table_name}'")

    # Upload in chunks with progress bar
    chunk_size = 5000  # adjust based on performance
    with tqdm(total=total_rows, desc=f"Uploading {table_name}", ncols=100, colour="green") as pbar:
        for start in range(0, total_rows, chunk_size):
            end = min(start + chunk_size, total_rows)
            chunk = df.iloc[start:end]
            chunk.to_sql(table_name, con=engine, if_exists="append", index=False)
            pbar.update(len(chunk))

    print(f"✅ Finished uploading {table_name}\n")
    time.sleep(0.5)

print("🎉 All files uploaded successfully to SQL Server database:", database)
