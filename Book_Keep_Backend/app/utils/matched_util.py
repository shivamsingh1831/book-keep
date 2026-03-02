def is_transaction_matched(bank_txn, invoice, tolerance=1.0, date_tolerance_days=3):
    from datetime import datetime
    from fuzzywuzzy import fuzz

    amount_match = abs(bank_txn["amount"] - invoice["total_amount"]) <= tolerance
    date_diff = abs((bank_txn["date"] - invoice["invoice_date"]).days)
    date_match = date_diff <= date_tolerance_days
    vendor_match = fuzz.partial_ratio(bank_txn["narration"].lower(), invoice["supplier_name"].lower()) > 80

    score = 0
    if amount_match: score += 0.5
    if date_match: score += 0.2
    if vendor_match: score += 0.3

    return score >= 0.8
