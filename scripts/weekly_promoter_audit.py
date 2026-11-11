"""Monday 8:30 AM IST promoter audit — the retainer justifier. Spec §8.4.

Auto-WhatsApp to each promoter's number:
- docs ingested this week by subtype (quotes/invoices/drawings/certs)
- revision conflicts flagged (superseded docs)
- tax invoices whose referenced PO number is missing from the vault

Linear: VLT-38.
"""
import asyncio

from arq import cron


async def run_audit() -> None:
    raise NotImplementedError


# Run Monday 08:30 IST (03:00 UTC)
# cron(run_audit, weekday=1, hour=3, minute=0)
if __name__ == "__main__":
    asyncio.run(run_audit())
