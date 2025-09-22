"""
Main processing functions for business card OCR and contact extraction
"""
import os, csv
from datetime import datetime
from utils.image_preprocess import load_and_rectify
from utils.ocr import ocr_with_vision_then_tesseract
from utils.parser import parse_contact_fields
from utils.sheets import SheetClient
from utils.dedupe import DedupeCache
import config

def process_folder(input_dir, output_dir, processed_dir):
    """Process business cards from input_dir, save to output_dir, move originals to processed_dir"""
    # Ensure directories exist
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)
    
    # Initialize CSV
    csv_path = os.path.join(output_dir, "contacts.csv")
    if not os.path.exists(csv_path):
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp","Name","Title","Company","Emails","Phones","Address","Website","SourceFile","NeedsReview"])
    
    # Get image files
    files = [os.path.join(input_dir, f) for f in os.listdir(input_dir)
             if f.lower().endswith((".png",".jpg",".jpeg",".tif",".tiff",".heic"))]
    files.sort()
    
    if not files:
        raise Exception("No supported image files found in input directory")
    
    # Initialize Google Sheets client (optional)
    sheet_client = None
    try:
        if os.path.exists(config.GOOGLE_SERVICE_ACCOUNT_JSON):
            sheet_client = SheetClient(config.GOOGLE_SERVICE_ACCOUNT_JSON, config.SHEET_ID, config.SHEET_TAB_NAME)
    except:
        pass  # Continue without sheets
    
    # Initialize dedup cache
    cache = DedupeCache(sheet_client)
    
    # Process files
    for file_path in files:
        try:
            img = load_and_rectify(file_path)
            text, field_conf = ocr_with_vision_then_tesseract(img)
            fields = parse_contact_fields(text)
            needs_review = 0

            # Confidence/validation flags
            if (field_conf is not None and field_conf < config.CONF_THRESHOLD) or \
               (not fields.get("emails") and not fields.get("phones")):
                needs_review = 1

            # Dedup by email/phone
            if not cache.is_dup(fields.get("emails"), fields.get("phones")):
                # Prepare row data
                row = [
                    datetime.utcnow().isoformat(),
                    fields.get("name",""),
                    fields.get("title",""),
                    fields.get("company",""),
                    " ; ".join(fields.get("emails", [])),
                    " / ".join(fields.get("phones", [])),
                    fields.get("address",""),
                    fields.get("website",""),
                    os.path.basename(file_path),
                    needs_review
                ]
                
                # Append to sheet if available
                if sheet_client:
                    try:
                        sheet_client.append_row(row)
                    except:
                        pass  # Continue without sheets
                
                # Add to dedup cache
                cache.add(fields.get("emails"), fields.get("phones"))
                
                # CSV backup
                with open(csv_path, "a", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(row)

            # Move to processed
            dst = os.path.join(processed_dir, os.path.basename(file_path))
            counter = 1
            base_dst = dst
            while os.path.exists(dst):
                name, ext = os.path.splitext(base_dst)
                dst = f"{name}_{counter}{ext}"
                counter += 1
            os.replace(file_path, dst)
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            continue