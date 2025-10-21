# SQL Server Data Import Automation ⚙️

A Python-based automation script that **creates a SQL Server database** (if it doesn’t exist) and **imports Excel/CSV files efficiently** — avoiding the manual and often inaccurate SSMS Import Wizard.

---

## 🎯 Purpose
This project automates the database creation and data import process using Python instead of relying on SQL Server Management Studio’s Import Wizard.  
It provides:
- Reliable table creation and data uploads
- Chunked inserts for large datasets
- Live progress tracking
- Full automation with zero manual clicks

---

## 🧰 Features
✅ Auto-detects Excel and CSV files  
✅ Creates the target database automatically if missing  
✅ Uses `pandas` + `SQLAlchemy` + `pyodbc` for robust connections  
✅ Displays live progress bars with `tqdm`  
✅ Skips empty files automatically  
✅ Optimized with `fast_executemany` for bulk inserts

---

## ⚙️ Setup

### 1. Install dependencies
```bash
pip install pandas sqlalchemy pyodbc tqdm openpyxl
