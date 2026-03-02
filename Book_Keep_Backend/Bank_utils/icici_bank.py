import pdfplumber
import re
import csv
from datetime import datetime

def extract_icici_transactions_pdf(pdf_path):
    transactions = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue
            
            lines = text.split('\n')
            
            for line in lines:
                # Common ICICI Format:
                # Date | particulars | chq | val date | debit | credit | balance
                # Regex to match start of line with date dd-mm-yyyy or dd/mm/yyyy
                
                # Format 1: 01-04-2023 ...
                match = re.match(
                    r'^(\d{2}[-/]\d{2}[-/]\d{4})\s+(.+?)\s+([\d,]+\.\d{2})?\s+([\d,]+\.\d{2})?\s+([\d,]+\.\d{2})$',
                    line.strip()
                )
                
                if match:
                    # This is a very broad match, might need refinement based on exact column structure
                    # Assuming last column is balance, invalid for simple regex without knowing columns
                    # Let's try searching for specific transaction patterns involving separate numeric columns
                    pass

                # Safer regex looking for: Date ... Amount ... Balance
                # Example: 12-01-2024 UPI/12345/Payee  500.00(Dr)  10000.00(Cr)
                # But PDF extraction often separates columns with spaces.
                
                # Pattern: Date (DD-MM-YYYY) ... Debit ... Credit ... Balance
                # Ignoring Chq/Val Date for generic match if possible, or accounting for them.
                
                # Robust Pattern for many ICICI statements:
                # Sr No. | Value Date | Transaction Date | Cheque Number | Transaction Remarks | Debit Amount | Credit Amount | Balance(INR)
                # Or:
                # Date | Mode | Paticulars | Depost | Withdrawal | Balance
                
                # Let's try a pattern that captures Date at start and 1-3 numbers at end
                
                # 01-02-2024 ... 10,000.00 0.00 50,000.00
                parts = re.split(r'\s{2,}', line.strip())
                
                # Check if first part is date
                date_str = parts[0]
                if not re.match(r'\d{2}[-/]\d{2}[-/]\d{4}', date_str):
                    continue
                    
                # Try to parse date
                try:
                    # Clean date string
                    date_str = date_str.replace('/', '-')
                    txn_date = datetime.strptime(date_str, "%d-%m-%Y")
                except ValueError:
                    continue

                # Identify columns from the back
                # Usually: [Debit, Credit, Balance] or [Withdrawal, Deposit, Balance]
                # If we have at least 4 items (Date, Desc, Amt1, Amt2...)
                if len(parts) < 4:
                    continue
                
                # Last is usually balance
                balance_str = parts[-1] 
                
                # Second to last might be Credit/Deposit
                credit_str = parts[-2]
                
                # Third to last might be Debit/Withdrawal
                debit_str = parts[-3] if len(parts) >= 4 else "0.00"
                
                # Everything else is description
                description = " ".join(parts[1:-3])

                # Helper to parse amount
                def parse_amount(s):
                    s = s.replace(',', '').replace('Cr', '').replace('Dr', '').strip()
                    if not s: return 0.0
                    try:
                        return float(s)
                    except:
                        return 0.0

                balance = parse_amount(balance_str)
                credit = parse_amount(credit_str)
                debit = parse_amount(debit_str)
                
                # NOTE: Logic might swap debit/credit depending on if valid generic columns are found
                # Typically if one is 0.00 or empty, the other is the values
                
                transactions.append({
                    "date": txn_date.strftime("%Y%m%d"),
                    "description": description,
                    "debit": debit,
                    "credit": credit,
                    "balance": balance
                })

    return transactions

def extract_icici_transactions_csv(csv_path):
    transactions = []
    try:
        with open(csv_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.reader(f)
            header_found = False
            headers = []
            
            # Map column indices
            idx_date = -1
            idx_desc = -1
            idx_amt = -1
            idx_cr_dr = -1
            idx_balance = -1

            for row in reader:
                # Skip empty rows
                if not row:
                    continue
                
                # Normalize row for header check
                row_lower = [str(cell).lower().strip() for cell in row]
                
                if not header_found:
                    # Looking for header: 'Value Date' or 'Transaction Date' AND 'Description' or 'Particulars'
                    # Based on user screenshot: No, Transact Id, Value Date, Txn Posted Date, ChequeNo, Description, Cr/Dr, Transaction Amount(INR), Available Balance(INR)
                    
                    if 'value date' in row_lower and 'description' in row_lower:
                        header_found = True
                        headers = row_lower
                        
                        # Find indices
                        try:
                            # Prefer 'Value Date', fallback to 'Transaction Date'
                            if 'value date' in headers:
                                idx_date = headers.index('value date')
                            elif 'transaction date' in headers:
                                idx_date = headers.index('transaction date')
                                
                            idx_desc = headers.index('description')
                            
                            # Amount logic
                            # User screenshot: "Transaction Amount(INR)" (I) and "Cr/Dr" (H)
                            # Let's find columns containing 'amount'
                            for i, h in enumerate(headers):
                                if 'amount' in h and 'balance' not in h:
                                    idx_amt = i
                                if 'cr/dr' in h or 'dr/cr' in h:
                                    idx_cr_dr = i
                                if 'balance' in h:
                                    idx_balance = i
                        except:
                            # Header parse failed
                            header_found = False
                        continue
                    else:
                        continue
                
                # Process Data Rows
                if header_found and len(row) > idx_date:
                    date_val = row[idx_date].strip()
                    # Skip if date is empty or header repetition
                    if not date_val or 'date' in date_val.lower():
                        continue
                    
                    # Parse Date
                    # Format in screenshot: ###### (Excel default?) or DD/MM/YYYY text?
                    # Since it is CSV, it might be raw text.
                    # User screenshot shows "######" which usually means column too narrow in Excel, 
                    # but the actual value is likely DD/MM/YYYY or DD-MM-YYYY.
                    txn_date = None
                    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d-%b-%Y"):
                        try:
                            # Handle typical Excel/CSV date quirks vs python strptime
                            txn_date = datetime.strptime(date_val, fmt)
                            break
                        except ValueError:
                            pass
                    
                    if not txn_date:
                        continue
                        
                    description = row[idx_desc].strip() if idx_desc != -1 else ""
                    
                    # Amount Parsing
                    amount = 0.0
                    is_credit = False # Default
                    
                    if idx_amt != -1:
                        amt_str = row[idx_amt].replace(',', '').strip()
                        try:
                            amount = float(amt_str)
                        except:
                            amount = 0.0
                    
                    if idx_cr_dr != -1:
                        cr_dr_val = row[idx_cr_dr].upper().strip()
                        if 'CR' in cr_dr_val:
                            is_credit = True
                        elif 'DR' in cr_dr_val:
                            is_credit = False
                    
                    # Balance Parsing
                    balance = 0.0
                    if idx_balance != -1:
                         bal_str = row[idx_balance].replace(',', '').strip()
                         try:
                             balance = float(bal_str)
                         except:
                             balance = 0.0

                    transactions.append({
                        "date": txn_date.strftime("%Y%m%d"),
                        "description": description,
                        "debit": 0.0 if is_credit else amount,
                        "credit": amount if is_credit else 0.0,
                        "balance": balance
                    })

    except Exception as e:
        print(f"Error parsing ICICI CSV: {e}")
        return []

    return transactions


def extract_icici_transactions(file_path):
    if file_path.lower().endswith('.csv'):
        return extract_icici_transactions_csv(file_path)
    else:
        return extract_icici_transactions_pdf(file_path)

