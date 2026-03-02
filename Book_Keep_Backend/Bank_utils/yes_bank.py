import csv
from datetime import datetime
import re
import pdfplumber

def extract_yesbank_transactions_pdf(pdf_path):
    transactions = []
    with pdfplumber.open(pdf_path) as pdf:
        current_txn = {}
        collecting = False

        for page in pdf.pages:
            lines = page.extract_text().split("\n")

            for line in lines:
                line = line.strip()

                # Case 1: New-style one-line format
                simple = re.match(
                    r"^(\d{2} [A-Za-z]{3} \d{4})\s+(\d{2} [A-Za-z]{3} \d{4})\s+([A-Z0-9]+)?\s+(.*?)\s+([\d,]+\.\d{2})?\s+([\d,]+\.\d{2})$",
                    line
                )
                if simple:
                    txn_date, val_date, ref, desc, amount, balance = simple.groups()
                    try:
                        date_fmt = datetime.strptime(txn_date, "%d %b %Y").strftime("%Y%m%d")
                        amount = float(amount.replace(",", ""))
                        balance = float(balance.replace(",", ""))
                        is_credit = "Credit Interest" in desc or "CMS" in desc or "INW" in line or "To:" in desc
                        transactions.append({
                            "date": date_fmt,
                            "description": desc.strip(),
                            "debit": 0.0 if is_credit else amount,
                            "credit": amount if is_credit else 0.0,
                            "balance": balance
                        })
                    except:
                        continue
                    continue

                # Case 2: Older format - multiline UPI block
                multi = re.match(
                    r"(\d{2}-[A-Za-z]{3}-\d{4})\s+(\d{2}-[A-Za-z]{3}-\d{4})\s+([A-Z0-9a-z/-]+)?\s*(.*?)\s+([\d,]+\.\d{2})?\s*([\d,]+\.\d{2})?\s+([\d,]+\.\d{2})$",
                    line
                )
                if multi:
                    if current_txn:
                        transactions.append(current_txn)
                    txn_date = multi.group(1)
                    description = multi.group(4).strip()
                    withdrawal = multi.group(5)
                    deposit = multi.group(6)
                    balance = multi.group(7)

                    current_txn = {
                        "date": datetime.strptime(txn_date, "%d-%b-%Y").strftime("%Y%m%d"),
                        "description": description,
                        "debit": float(withdrawal.replace(",", "")) if withdrawal else None,
                        "credit": float(deposit.replace(",", "")) if deposit else None,
                        "balance": float(balance.replace(",", ""))
                    }
                    collecting = True
                    continue
                elif collecting:
                    current_txn["description"] += " " + line.strip()

        if current_txn:
            transactions.append(current_txn)

    return transactions

def extract_yesbank_transactions_csv(csv_path):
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
                    # Generic header search
                    if any(x in row_lower for x in ['date', 'txn date', 'transaction date']) and \
                       any(x in row_lower for x in ['description', 'narration', 'particulars']):
                        header_found = True
                        headers = row_lower
                        
                        # Find indices
                        for i, h in enumerate(headers):
                            if 'date' in h and idx_date == -1: idx_date = i
                            if ('description' in h or 'narration' in h or 'particulars' in h) and idx_desc == -1: idx_desc = i
                            if 'balance' in h: idx_balance = i
                            if 'debit' in h or 'withdrawal' in h or 'dr' == h: idx_debit = i
                            if 'credit' in h or 'deposit' in h or 'cr' == h: idx_credit = i
                        continue
                
                if header_found and len(row) > idx_date:
                    date_val = row[idx_date].strip()
                    if not date_val or 'date' in date_val.lower(): continue
                    
                    txn_date = None
                    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%Y-%m-%d"):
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

def extract_yesbank_transactions(file_path):
    if file_path.lower().endswith('.csv'):
        return extract_yesbank_transactions_csv(file_path)
    return extract_yesbank_transactions_pdf(file_path)


# def clean_amount(val):
#     if val:
#         return float(val.replace(',', '').strip())
#     return 0.0

# def extract_transactions_from_hdfc_pdf(pdf_path):
#     transactions = []

#     with pdfplumber.open(pdf_path) as pdf:
#         for page in pdf.pages:
#             text = page.extract_text()
#             if not text:
#                 continue

#             lines = text.split('\n')

#             for line in lines:
#                 # Match lines starting with dd/mm/yy and ending with amounts
#                 match = re.match(
#                     r'^(\d{2}/\d{2}/\d{2})\s+(.+?)\s+(\d{2}/\d{2}/\d{2})?\s*([0-9,]+\.\d{2})?\s*([0-9,]+\.\d{2})?\s+([0-9,]+\.\d{2})$',
#                     line
#                 )

#                 if match:
#                     date_str, narration, _, withdrawal, deposit, _ = match.groups()
#                     try:
#                         txn_date = datetime.strptime(date_str, '%d/%m/%y')
#                     except ValueError:
#                         continue

#                     narration = narration.strip()
#                     chq_match = re.search(r'\b(\d{11,})\b', narration)
#                     chq_no = chq_match.group(1) if chq_match else ""

#                     amount = 0.0
#                     if deposit:
#                         amount = clean_amount(deposit)
#                     elif withdrawal:
#                         amount = -clean_amount(withdrawal)

#                     transactions.append({
#     'date': txn_date.strftime('%Y%m%d'),
#     'narration': narration,
#     'chq_no': chq_no,
#     'amount': amount
# })


#     print(transactions)
#     return transactions



