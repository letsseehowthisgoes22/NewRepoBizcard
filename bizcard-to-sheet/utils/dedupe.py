from rapidfuzz import fuzz

class DedupeCache:
    def __init__(self, sheet_client=None):
        self.emails = set()
        self.phones = set()

        if sheet_client is None:
            return

        try:
            rows, header = sheet_client.all_rows()
        except Exception:
            return

        try:
            e_idx = header.index("Emails")
        except ValueError:
            e_idx = None
        try:
            p_idx = header.index("Phones")
        except ValueError:
            p_idx = None

        if rows and e_idx is not None:
            for r in rows:
                for e in r[e_idx].split(";"):
                    e = e.strip().lower()
                    if e:
                        self.emails.add(e)
        if rows and p_idx is not None:
            for r in rows:
                for p in r[p_idx].split("/"):
                    p = p.strip()
                    if p:
                        self.phones.add(p)

    def is_dup(self, emails, phones):
        emails = emails or []
        phones = phones or []
        for e in emails:
            if e.lower() in self.emails:
                return True
        for p in phones:
            if p in self.phones:
                return True
        return False

    def add(self, emails, phones):
        for e in (emails or []):
            self.emails.add(e.lower())
        for p in (phones or []):
            self.phones.add(p)
