# BizCard → Google Sheet (macOS, local)
A portable tool that reads business card photos, extracts contact fields, dedupes, and appends to a Google Sheet. Uses **Google Vision (primary)** + **Tesseract (fallback)** for high accuracy.

## What you’ll deliver
- Drag card photos into `input/` → tool OCRs + parses → appends to your Google Sheet (+ CSV backup).
- Deduped by email/phone. Low-confidence fields flagged in the Sheet.

---

## 1) Prereqs (macOS)
1. Install Homebrew (if you don’t have it):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
2. Install Tesseract:
   ```bash
   brew install tesseract
   ```
3. Install Python 3.10+ (if needed):
   ```bash
   brew install python
   ```

---

## 2) Create a virtualenv & install deps
```bash
cd bizcard-to-sheet
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 3) Google Cloud setup (once)
1. Go to https://console.cloud.google.com/ → create/select a project.
2. **Enable APIs**: “Vision API” and “Google Sheets API”.
3. **Create a Service Account** (one is fine for both APIs). Grant basic role (Editor) or specific roles for Sheets.
4. **Create a JSON key** for the service account → download it and place as: `creds/service_account.json`.
5. Open your target Google Sheet → **Share** with the service account email (found inside the JSON, looks like `name@project.iam.gserviceaccount.com`) with **Editor** access.
6. Put your **Sheet ID** into `config.py` (see below). Sheet ID is the long string in the URL between `/d/` and `/edit`.

---

## 4) Configure
Edit `config.py`:
- `GOOGLE_SERVICE_ACCOUNT_JSON = "creds/service_account.json"`
- `SHEET_ID = "<YOUR_SHEET_ID>"`
- `SHEET_TAB_NAME = "Sheet1"` (or your tab name)
- Optional thresholds and patterns.

Create the header row in your Sheet (row 1) exactly like this (or change in config):
```
Timestamp,Name,Title,Company,Emails,Phones,Address,Website,SourceFile,NeedsReview
```

---

## 5) Run
**Option A: process everything currently in `input/` and exit**
```bash
python main.py --oneshot
```

**Option B: keep watching `input/` and auto-process new files**
```bash
python main.py --watch
```

Results:
- Appended to your Google Sheet.
- CSV backup at `output/contacts.csv` (accumulates).
- Original files moved to `processed/` after success.

---

## 6) Hand-off to someone else
- Zip the folder (keep `creds/service_account.json` if you want it turn-key).
- They install Homebrew/Python/Tesseract, run `pip install -r requirements.txt`, edit `config.py` with their Sheet, and run.

---

## Notes
- Vision usage: 1,000 images/month are typically free; beyond is cheap.
- If Vision is unreachable, we fallback to Tesseract automatically.
- Low-confidence fields mark `NeedsReview=1` in the Sheet.

