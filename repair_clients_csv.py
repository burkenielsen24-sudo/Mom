# repair_clients_csv.py
import os
import shutil
import pandas as pd
import csv

# Resolve data folder whether script is in root or data folder
script_dir = os.path.abspath(os.path.dirname(__file__))
if os.path.basename(script_dir).lower() == 'data':
    data_dir = script_dir
else:
    data_dir = os.path.join(script_dir, 'data')

clients_csv = os.path.join(data_dir, 'clients.csv')
backup_csv = os.path.join(data_dir, 'clients_repaired_backup.csv')

expected = ["id","name","email","phone","preferred_contact","timeline","address","source","tags","optin_email","optin_sms","status","notes"]

if not os.path.exists(clients_csv):
    print("clients.csv not found at:", clients_csv)
    raise SystemExit(1)

# Backup original
shutil.copy2(clients_csv, backup_csv)
print("Backup created at:", backup_csv)

try:
    # Read while skipping malformed lines
    df = pd.read_csv(backup_csv, dtype=str, on_bad_lines='skip', engine='python')
    # Keep only expected columns and add any missing columns (empty)
    df = df.reindex(columns=[c for c in expected if c in df.columns] + [c for c in expected if c not in df.columns])
    # Write cleaned CSV with minimal quoting
    df.to_csv(clients_csv, index=False, quoting=csv.QUOTE_MINIMAL)
    print("Repaired clients.csv written to:", clients_csv)
except Exception as e:
    print("Repair failed:", e)
    # Restore original if something went wrong
    shutil.copy2(backup_csv, clients_csv)
    print("Original restored from backup.")