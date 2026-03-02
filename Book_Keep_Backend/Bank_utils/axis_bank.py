import pdfplumber
import re
import csv
from datetime import datetime

def extract_axis_transactions_pdf(pdf_path):
    transactions = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue
            
            lines = text.split('\n')
            
            for line in lines:
                # Axis Format often:
                # Tran Date | Chq No | Particulars | Debit | Credit | Balance | Init Br
                # 01-01-2023 ... ... ... 
                
                parts = re.split(r'\s{2,}', line.strip())
                
                if len(parts) < 5:
                    continue
                    
                date_str = parts[0]
                # Check for DD-MM-YYYY
                if not re.match(r'\d{2}-\d{2}-\d{4}', date_str):
                    continue
                    
                try:
                    txn_date = datetime.strptime(date_str, "%d-%m-%Y")
                except ValueError:
                    continue
                    
                # Assuming last is branch or balance, usually last numeric is balance
                # Let's try to identify amounts at the end
                
                # Try to parse the last 3 tokens as potential generic amounts if they look like numbers
                # Axis columns: Debit | Credit | Balance
                
                def is_amount(s):
                    return re.match(r'^[\d,]+\.\d{2}$', s.replace('Cr','').replace('Dr','').strip())

                # Work backwards
                balance = 0.0
                credit = 0.0
                debit = 0.0
                
                # Find Balance (last amount-like field)
                idx_balance = -1
                if is_amount(parts[-1]):
                    idx_balance = -1
                elif is_amount(parts[-2]): # Maybe last col is Branch ID
                    idx_balance = -2
                else:
                    # Fallback pattern check for older formats
                    pass

                if idx_balance:
                    balance_str = parts[idx_balance]
                    credit_str = parts[idx_balance-1]
                    debit_str = parts[idx_balance-2]
                    
                    # Description is everything before debit
                    # CAREFUL: Axis sometimes puts Chq No as second column
                    # 01-01-2023 123456 ...
                    
                    desc_end_idx = idx_balance - 2
                    description = " ".join(parts[1:desc_end_idx])
                    
                    def parse_amt(s):
                        try:
                            return float(s.replace(',', '').replace('Cr','').replace('Dr','').strip())
                        except:
                            return 0.0

                    balance = parse_amt(balance_str)
                    credit = parse_amt(credit_str) if is_amount(credit_str) else 0.0
                    debit = parse_amt(debit_str) if is_amount(debit_str) else 0.0
                    
                    transactions.append({
                        "date": txn_date.strftime("%Y%m%d"),
                        "description": description,
                        "debit": debit,
                        "credit": credit,
                        "balance": balance
                    })

    return transactions

def extract_axis_transactions_csv(csv_path):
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
                    if any(x in row_lower for x in ['date', 'txn date', 'transaction date']) and \
                       any(x in row_lower for x in ['particulars', 'narration', 'description']):
                        header_found = True
                        headers = row_lower
                        
                        for i, h in enumerate(headers):
                            if 'date' in h and idx_date == -1: idx_date = i
                            if ('particulars' in h or 'narration' in h) and idx_desc == -1: idx_desc = i
                            if 'balance' in h: idx_balance = i
                            if 'debit' in h or 'withdrawal' in h or 'dr' == h: idx_debit = i
                            if 'credit' in h or 'deposit' in h or 'cr' == h: idx_credit = i
                        continue
                
                if header_found and len(row) > idx_date:
                    date_val = row[idx_date].strip()
                    if not date_val or 'date' in date_val.lower(): continue
                    
                    txn_date = None
                    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%d %b %Y"):
                        try:
                            txn_date = datetime.strptime(date_val, fmt)
                            break
                        except ValueError: pass
                    
                    if not txn_date: continue
                    
                    desc = row[idx_desc].strip() if idx_desc != -1 else ""
                    
                    def parse_float(val):
                        if not val: return 0.0
                        return float(str(val).replace(',', '').replace('Cr','').replace('Dr','').strip())

                    debit = parse_float(row[idx_debit]) if idx_debit != -1 else 0.0
                    credit = parse_float(row[idx_credit]) if idx_credit != -1 else 0.0
                    balance = parse_float(row[idx_balance]) if idx_balance != -1 else 0.0
                    
                    transactions.append({
                        "date": txn_date.strftime("%Y%m%d"),
                        "description": desc,
                        "debit": debit,
                        "credit": credit,
                        "balance": balance
                    })
    except Exception as e:
        print(f"CSV Parse Error: {e}")
        return []
    return transactions

def extract_axis_transactions(file_path):
    if file_path.lower().endswith('.csv'):
        return extract_axis_transactions_csv(file_path)
    return extract_axis_transactions_pdf(file_path)
