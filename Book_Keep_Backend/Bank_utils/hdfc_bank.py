import pdfplumber
import re
import csv
from datetime import datetime

def clean_amount(value):
    """Clean and convert string amount to float."""
    return float(value.replace(",", ""))

def extract_hdfc_transactions_pdf(pdf_path):
    transactions = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            # print(text)
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                # Match lines starting with dd/mm/yy and ending with amounts
                match = re.match(
                    r'^(\d{2}/\d{2}/\d{2})\s+(.+?)\s+(\d{2}/\d{2}/\d{2})?\s*([0-9,]+\.\d{2})?\s*([0-9,]+\.\d{2})?\s+([0-9,]+\.\d{2})$',
                    line
                )

                if match:
                    date_str, narration, _, withdrawal, deposit, _ = match.groups()
                    try:
                        txn_date = datetime.strptime(date_str, '%d/%m/%y')
                    except ValueError:
                        continue

                    narration = narration.strip()
                    chq_match = re.search(r'\b(\d{11,})\b', narration)
                    chq_no = chq_match.group(1) if chq_match else ""

                    amount = 0.0
                    if deposit:
                        amount = clean_amount(deposit)
                    elif withdrawal:
                        amount = -clean_amount(withdrawal)

                    transactions.append({
                        'date': txn_date,
                        'narration': narration,
                        'chq_no': chq_no,
                        'amount': amount
                    })

    return transactions

def extract_hdfc_transactions_csv(csv_path):
    transactions = []
    try:
        with open(csv_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.reader(f)
            header_found = False
            headers = []
            
            idx_date = -1
            idx_desc = -1
            idx_debit = -1
            idx_credit = -1
            idx_balance = -1
            
            for row in reader:
                if not row: continue
                row_lower = [str(c).lower().strip() for c in row]
                
                if not header_found:
                    if any(x in row_lower for x in ['date', 'txn date', 'value date']) and \
                       any(x in row_lower for x in ['narration', 'description', 'particulars']):
                        header_found = True
                        headers = row_lower
                        
                        for i, h in enumerate(headers):
                            if 'date' in h and idx_date == -1: idx_date = i
                            if ('narration' in h or 'description' in h or 'particulars' in h) and idx_desc == -1: idx_desc = i
                            if 'balance' in h: idx_balance = i
                            if 'debit' in h or 'withdrawal' in h: idx_debit = i
                            if 'credit' in h or 'deposit' in h: idx_credit = i
                        continue

                if header_found and len(row) > idx_date:
                    date_val = row[idx_date].strip()
                    if not date_val or 'date' in date_val.lower(): continue
                    
                    txn_date = None
                    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d %b %Y"):
                        try:
                            # HDFC CSV often has dd/mm/yy or dd/mm/yyyy
                            txn_date = datetime.strptime(date_val, fmt)
                            break
                        except ValueError: pass
                    
                    if not txn_date: continue
                    
                    narration = row[idx_desc].strip() if idx_desc != -1 else ""
                    
                    def parse_float(val):
                        if not val: return 0.0
                        return float(str(val).replace(',', '').strip())

                    debit = parse_float(row[idx_debit]) if idx_debit != -1 else 0.0
                    credit = parse_float(row[idx_credit]) if idx_credit != -1 else 0.0
                    
                    # HDFC logic usually combines amount with sign in backend
                    # But keeping separate here
                    amount = credit if credit > 0 else -debit
                    
                    transactions.append({
                        'date': txn_date,
                        'narration': narration,
                        'chq_no': "",
                        'amount': amount
                    })
    except Exception as e:
        print(f"CSV Parse Error: {e}")
        return []
        
    return transactions

def extract_hdfc_transactions(file_path):
    if file_path.lower().endswith('.csv'):
        return extract_hdfc_transactions_csv(file_path)
    return extract_hdfc_transactions_pdf(file_path)
