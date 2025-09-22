#!/usr/bin/env python3
"""
CLI runner for business card processing - preserves original CLI functionality
"""
import os, sys, time, csv, argparse
from datetime import datetime
from utils.image_preprocess import load_and_rectify
from utils.ocr import ocr_with_vision_then_tesseract
from utils.parser import parse_contact_fields
from utils.sheets import SheetClient
from utils.dedupe import DedupeCache
import config

def ensure_dirs():
    os.makedirs(config.INPUT_DIR, exist_ok=True)
    os.makedirs(config.PROCESSED_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(config.CSV_PATH), exist_ok=True)

def process_file(path, sheet_client, cache):
    try:
        img = load_and_rectify(path)
        text, field_conf = ocr_with_vision_then_tesseract(img)
        fields = parse_contact_fields(text)
        needs_review = 0

        # Confidence/validation flags
        if (field_conf is not None and field_conf < config.CONF_THRESHOLD) or \
           (not fields.get("emails") and not fields.get("phones")):
            needs_review = 1

        # Dedup by email/phone
        if cache.is_dup(fields.get("emails"), fields.get("phones")):
            print(f"[SKIP] Duplicate by email/phone → {os.path.basename(path)}")
        else:
            # Append to sheet
            row = [
                datetime.utcnow().isoformat(),
                fields.get("name",""),
                fields.get("title",""),
                fields.get("company",""),
                " ; ".join(fields.get("emails", [])),
                " / ".join(fields.get("phones", [])),
                fields.get("address",""),
                fields.get("website",""),
                os.path.basename(path),
                needs_review
            ]
            sheet_client.append_row(row)
            cache.add(fields.get("emails"), fields.get("phones"))
            # CSV backup
            write_csv_row(row)

        # Move to processed
        dst = os.path.join(config.PROCESSED_DIR, os.path.basename(path))
        os.replace(path, dst)
        print(f"[OK] {os.path.basename(path)} → processed")
    except Exception as e:
        print(f"[ERROR] {os.path.basename(path)}: {e}")

def init_csv():
    if not os.path.exists(config.CSV_PATH):
        with open(config.CSV_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp","Name","Title","Company","Emails","Phones","Address","Website","SourceFile","NeedsReview"])

def write_csv_row(row):
    with open(config.CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(row)

def oneshot(sheet_client, cache):
    files = [os.path.join(config.INPUT_DIR, f) for f in os.listdir(config.INPUT_DIR)
             if f.lower().endswith((".png",".jpg",".jpeg",".tif",".tiff",".heic"))]
    files.sort()
    if not files:
        print("No images found in input/. Drop card photos there and re-run.")
        return
    for p in files:
        process_file(p, sheet_client, cache)

def watch(sheet_client, cache):
    try:
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
    except ImportError:
        print("watchdog not installed. Run: pip install watchdog")
        return

    class Handler(FileSystemEventHandler):
        def on_created(self, event):
            if event.is_directory: return
            if not event.src_path.lower().endswith((".png",".jpg",".jpeg",".tif",".tiff",".heic")): return
            # small delay to ensure write finished
            time.sleep(0.5)
            process_file(event.src_path, sheet_client, cache)

    observer = Observer()
    observer.schedule(Handler(), config.INPUT_DIR, recursive=False)
    observer.start()
    print("Watching input/ ... Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    ensure_dirs()
    init_csv()

    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--oneshot", action="store_true", help="Process existing files in input/ then exit")
    group.add_argument("--watch", action="store_true", help="Watch input/ and process new files automatically")
    group.add_argument("--gui", action="store_true", help="Launch GUI application")
    args = parser.parse_args()

    if args.gui:
        from app.gui import run_gui
        run_gui()
        sys.exit(0)

    sheet = SheetClient(config.GOOGLE_SERVICE_ACCOUNT_JSON, config.SHEET_ID, config.SHEET_TAB_NAME)
    cache = DedupeCache(sheet)

    if args.oneshot:
        oneshot(sheet, cache)
    else:
        watch(sheet, cache)
