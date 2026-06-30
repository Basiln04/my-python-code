from pathlib import Path
import datetime
import os

# AppData のログフォルダ
APPDATA_DIR = Path(os.getenv("APPDATA")) / "PhotoSelector" / "logs"
APPDATA_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = APPDATA_DIR / "PhotoSelector.log"


def log(message: str):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}\n"

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)