import asyncio

invoice_locks: dict[int, asyncio.Lock] = {}

def get_invoice_lock(invoice_id: int) -> asyncio.Lock:
    """Get or create a lock for a specific invoice ID."""
    if invoice_id not in invoice_locks:
        invoice_locks[invoice_id] = asyncio.Lock()
    return invoice_locks[invoice_id]