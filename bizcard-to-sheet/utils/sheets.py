import gspread
from google.oauth2.service_account import Credentials

SCOPE = ["https://www.googleapis.com/auth/spreadsheets"]

class SheetClient:
    def __init__(self, service_account_json, sheet_id, tab_name):
        creds = Credentials.from_service_account_file(service_account_json, scopes=SCOPE)
        gc = gspread.authorize(creds)
        self.sh = gc.open_by_key(sheet_id)
        self.ws = self.sh.worksheet(tab_name)
        # cache existing (email, phone)
        self._rows = self.ws.get_all_values()
        self._header = self._rows[0] if self._rows else []
        self._rows = self._rows[1:] if len(self._rows) > 1 else []

    def append_row(self, row):
        self.ws.append_row(row, value_input_option="USER_ENTERED")

    def all_rows(self):
        return self._rows, self._header
