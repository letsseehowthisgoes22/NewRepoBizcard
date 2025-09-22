import os
import csv
import cv2
import imutils
import numpy as np
from PIL import Image
import pillow_heif

# Register HEIF opener with Pillow
pillow_heif.register_heif_opener()

def load_and_rectify(path):
    """Load image and apply perspective correction for business cards"""
    # Handle HEIC files by converting through PIL first
    if path.lower().endswith('.heic'):
        pil_image = Image.open(path)
        # Convert to RGB if needed
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        # Convert PIL to OpenCV format
        orig = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    else:
        orig = cv2.imread(path)
    
    if orig is None:
        raise RuntimeError("Unable to read image")

    image = imutils.resize(orig, width=700)
    ratio = orig.shape[1] / float(image.shape[1])

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5,5), 0)
    edged = cv2.Canny(gray, 30, 150)
    cnts = cv2.findContours(edged.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)
    cnts = sorted(cnts, key=cv2.contourArea, reverse=True)[:5]

    cardCnt = None
    for c in cnts:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4:
            cardCnt = approx
            break

    if cardCnt is not None:
        warped = imutils.perspective.four_point_transform(orig, cardCnt.reshape(4,2) * ratio)
    else:
        warped = orig.copy()

    # Preprocess for OCR
    gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    gray = cv2.bilateralFilter(gray, 9, 75, 75)
    sharp = cv2.addWeighted(gray, 1.5, cv2.GaussianBlur(gray,(0,0),1.0), -0.5, 0)
    thr = cv2.adaptiveThreshold(sharp,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,31,10)
    return thr

def ensure_dirs(input_dir, processed_dir, output_dir):
    """Ensure required directories exist"""
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

def init_csv(csv_path):
    """Initialize CSV file with headers if it doesn't exist"""
    if not os.path.exists(csv_path):
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp","Name","Title","Company","Emails","Phones","Address","Website","SourceFile","NeedsReview"])

def write_csv_row(csv_path, row):
    """Append a row to the CSV file"""
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(row)

def get_image_files(directory):
    """Get list of supported image files from directory"""
    if not os.path.exists(directory):
        return []
    
    files = [os.path.join(directory, f) for f in os.listdir(directory)
             if f.lower().endswith((".png",".jpg",".jpeg",".tif",".tiff",".heic"))]
    files.sort()
    return files

def move_to_processed(file_path, processed_dir):
    """Move processed file to processed directory"""
    dst = os.path.join(processed_dir, os.path.basename(file_path))
    # Handle duplicate names by adding a counter
    counter = 1
    base_dst = dst
    while os.path.exists(dst):
        name, ext = os.path.splitext(base_dst)
        dst = f"{name}_{counter}{ext}"
        counter += 1
    
    os.replace(file_path, dst)
    return dst