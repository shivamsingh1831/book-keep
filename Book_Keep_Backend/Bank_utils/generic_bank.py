import csv
import re
import pdfplumber
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import List, Dict, Any, Optional

class UniversalBankParser:
    def __init__(self):
        # Expanded date formats for international banks
        self.date_formats = [
            "%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y", "%m/%d/%Y",
            "%d-%b-%Y", "%d %b %Y", "%b %d, %Y", "%b %d %Y", "%B %d %Y",
            "%Y-%m-%d", "%Y/%m/%d", "%d/%m/%y"
        ]
        
        self.headers_map = {
            'date': ['date', 'txn date', 'transaction date', 'value date', 'post date', 'tran date'],
            'description': ['description', 'narration', 'particulars', 'remarks', 'details', 'transaction remarks'],
            'debit': ['debit', 'withdrawal', 'dr', 'dr amount', 'withdrawal amount', 'money out'],
            'credit': ['credit', 'deposit', 'cr', 'cr amount', 'deposit amount', 'money in'],
            'balance': ['balance', 'bal', 'closing balance', 'available balance', 'running balance']
        }

    def parse_money(self, value: Any) -> Decimal:
        """Parse currency safely using Decimal to avoid floating-point errors."""
        if value is None or str(value).strip() == "":
            return Decimal("0.00")
        
        s = str(value).replace(',', '').strip()
        
        # Remove non-numeric chars except . and -
        cleaned = re.sub(r'[^\d.\-]', '', s)
        
        try:
            if not cleaned or cleaned == "." or cleaned == "-": return Decimal("0.00")
            return Decimal(cleaned).quantize(Decimal("0.00"))
        except (InvalidOperation, ValueError):
            return Decimal("0.00")

    def parse_date(self, date_str: str) -> Optional[datetime]:
        if not date_str or not isinstance(date_str, str):
            return None
        
        # Remove ordinal suffixes like 1st, 2nd, 3rd
        clean_date = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_str.strip())
        
        for fmt in self.date_formats:
            try:
                return datetime.strptime(clean_date, fmt)
            except ValueError:
                continue
        return None

    def map_columns(self, header_row: List[str]) -> Dict[str, int]:
        """Maps header strings to standardized keys."""
        indices = {key: -1 for key in self.headers_map.keys()}
        indices['amount'] = -1
        
        header_lower = [str(h).lower().strip() for h in header_row]
        
        for col_idx, cell in enumerate(header_lower):
            cell = cell.replace('\n', ' ')
            
            for key, keywords in self.headers_map.items():
                # Use word boundaries for matching to avoid partial matches (e.g. 'cr' in 'description')
                for kw in keywords:
                    # Regex: \b keyword \b. Escape keyword to handle special chars if any.
                    # Since keywords are mostly alphanumeric, escape is safe.
                    pattern = r'\b' + re.escape(kw) + r'\b'
                    if re.search(pattern, cell):
                        if indices[key] == -1: # Map first match
                            indices[key] = col_idx
                        break
            
            # Special logic for Amount (generic)
            if 'amount' in cell and indices['debit'] == -1 and indices['credit'] == -1:
                 # Check if 'amount' is in cell with boundary?
                 # 'amount' is a safe word usually.
                 if re.search(r'\bamount\b', cell):
                     indices['amount'] = col_idx
        
        return indices

    def parse_csv(self, file_path: str) -> List[Dict[str, Any]]:
        transactions = []
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                reader = list(csv.reader(f))
                
            # 1. Find the header row
            header_idx = -1
            indices = {}
            for i, row in enumerate(reader[:20]):
                indices = self.map_columns(row)
                if indices['date'] != -1:
                     header_idx = i
                     break
            
            if header_idx == -1: return []

            # 2. Process data rows
            for row in reader[header_idx + 1:]:
                max_idx = max(indices.values()) if indices else 0
                if len(row) <= max_idx: continue
                
                if indices['date'] == -1 or not row[indices['date']]: continue
                
                txn_date = self.parse_date(row[indices['date']])
                if not txn_date: continue

                transactions.append(self._build_dict(row, indices, txn_date))
        except Exception as e:
            print(f"Universal CSV Parse Error: {e}")
            return []
        
        return transactions

    def parse_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        transactions = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables:
                        if not table or len(table) < 2: continue
                        
                        table_header_idx = -1
                        table_indices = {}
                        
                        for i, row in enumerate(table[:3]):
                            clean_row = [c if c else '' for c in row]
                            idxs = self.map_columns(clean_row)
                            if idxs['date'] != -1:
                                table_indices = idxs
                                table_header_idx = i
                                break
                        
                        if table_header_idx == -1: continue 

                        for row in table[table_header_idx + 1:]:
                            if not row or not any(row): continue
                            clean_row = [c if c else '' for c in row]
                            
                            max_idx = max(table_indices.values())
                            if len(clean_row) <= max_idx: continue

                            txn_date = self.parse_date(clean_row[table_indices['date']])
                            if not txn_date: continue
                            
                            transactions.append(self._build_dict(clean_row, table_indices, txn_date))
        except Exception as e:
             print(f"Universal PDF Parse Error: {e}")
             return []
             
        return transactions

    def _build_dict(self, row, indices, txn_date) -> Dict[str, Any]:
        """Helper to structure the transaction object."""
        debit = Decimal("0.00")
        credit = Decimal("0.00")
        
        if indices['debit'] != -1:
            debit = self.parse_money(row[indices['debit']])
        
        if indices['credit'] != -1:
            credit = self.parse_money(row[indices['credit']])
        
        if indices['debit'] == -1 and indices['credit'] == -1 and indices['amount'] != -1:
            amt = self.parse_money(row[indices['amount']])
            if amt < 0: 
                debit = abs(amt)
            else: 
                credit = amt

        balance = 0.0
        if indices['balance'] != -1:
             balance = float(self.parse_money(row[indices['balance']]))

        return {
            "date": txn_date.strftime("%Y%m%d"),
            "description": row[indices['description']].strip() if indices['description'] != -1 else "",
            "debit": float(debit),
            "credit": float(credit),
            "balance": balance
        }

def extract_transactions(file_path: str):
    parser = UniversalBankParser()
    if file_path.lower().endswith('.csv'):
        return parser.parse_csv(file_path)
    return parser.parse_pdf(file_path)

if __name__ == "__main__":
    pass
