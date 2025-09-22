# === User config ===
GOOGLE_SERVICE_ACCOUNT_JSON = "creds/service_account.json"

# Google Sheet target
SHEET_ID = "PUT_YOUR_SHEET_ID_HERE"
SHEET_TAB_NAME = "Sheet1"

# CSV backup file
CSV_PATH = "output/contacts.csv"

# Input/Output dirs
INPUT_DIR = "input"
PROCESSED_DIR = "processed"

# OCR settings
CONF_THRESHOLD = 0.85   # below this → NeedsReview
RUN_TESSERACT_IF_MISSING_CORE_FIELDS = True

# Parsing settings
TITLE_KEYWORDS = [
    "Manager","Director","Executive","Officer","Engineer","Developer","President",
    "Consultant","Analyst","Specialist","Lead","Head","Founder","Owner","Marketing",
    "Sales","Representative","Agent","Chair","Professor","Architect","Accountant",
    "Attorney","Lawyer","Doctor","Designer","Coordinator","Administrator","Supervisor",
    "Vice President","VP","CEO","CFO","CTO","COO"
]
COMPANY_KEYWORDS = ["Inc","Inc.","LLC","Ltd","Ltd.","Corp","Corporation","Company",
                    "Industries","Solutions","Technologies","Systems","University","Co."]
