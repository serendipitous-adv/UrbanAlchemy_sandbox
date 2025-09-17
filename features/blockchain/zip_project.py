import shutil
import os
from datetime import datetime
import zipfile

# --------------------------
# Configuration
# --------------------------
project_folder = os.path.dirname(os.path.abspath(__file__))
output_folder = os.path.join(project_folder, "zips")
os.makedirs(output_folder, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
zip_name = f"UrbanAlchemy_sandbox_{timestamp}.zip"
zip_path = os.path.join(output_folder, zip_name)

# --------------------------
# Helper to filter unwanted folders/files
# --------------------------
EXCLUDE_DIRS = {'.venv_new', '.venv', '__pycache__', '.git', 'backups', 'zips'}
INCLUDE_EXTS = {'.py', '.txt', '.md', '.json'}

# The name for the placeholder environment file
ENV_EXAMPLE_NAME = ".env.example"

# --------------------------
# Create the zip with filtering, ZIP64, and safe env
# --------------------------
with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, allowZip64=True) as zipf:
    for root, dirs, files in os.walk(project_folder):
        # Skip unwanted directories
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for file in files:
            abs_path = os.path.join(root, file)
            rel_path = os.path.relpath(abs_path, project_folder)

            # Skip the real .env and backups
            if file == ".env":
                # Replace with a placeholder file in the zip
                zipf.writestr(ENV_EXAMPLE_NAME, "# Copy this file to .env and fill in your secrets\nDISCORD_TOKEN=YOUR_TOKEN_HERE\n")
                continue

            if os.path.splitext(file)[1] in INCLUDE_EXTS or file.endswith(".env.example"):
                zipf.write(abs_path, rel_path)

print(f"✅ Clean, safe project zip created: {zip_path}")
