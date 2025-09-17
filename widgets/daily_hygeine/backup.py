# backup.py
import os
import shutil
from datetime import date

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(PROJECT_DIR, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

FILES_TO_BACKUP = [".env", "config.json"]  # Add other critical files here
today = date.today().isoformat()

for file_name in FILES_TO_BACKUP:
    src = os.path.join(PROJECT_DIR, file_name)
    if os.path.exists(src):
        dst = os.path.join(BACKUP_DIR, f"{file_name}.{today}.backup")
        shutil.copy2(src, dst)
        print(f"Backed up {file_name} -> {dst}")
