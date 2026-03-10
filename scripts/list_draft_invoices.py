import os
import asyncio
from dotenv import load_dotenv
from backend.mcp_servers.odoo.odoo_client import OdooClient

async def main():
    load_dotenv()
    
    url = os.getenv("ODOO_URL", "http://localhost:8069")
    db = os.getenv("ODOO_DATABASE", "ai_employee")
    username = os.getenv("ODOO_USERNAME", "")
    api_key = os.getenv("ODOO_API_KEY", "")
    dev_mode = os.getenv("DEV_MODE", "true").lower() == "true"

    client = OdooClient(
        url=url,
        db=db,
        username=username,
        api_key=api_key,
        dev_mode=dev_mode
    )

    if not dev_mode:
        try:
            await asyncio.to_thread(client.authenticate)
        except Exception as e:
            print(f"Authentication failed: {e}")
            return
    else:
        client._uid = 1
        print("[DEV_MODE] Simulating authentication")

    try:
        invoices = await asyncio.to_thread(
            client.list_invoices,
            status="draft"
        )
        
        if not invoices:
            print("No draft invoices found.")
            return

        print(f"Found {len(invoices)} draft invoice(s):")
        for inv in invoices:
            print(f"- ID: {inv['id']} | Ref: {inv['number']} | Customer: {inv['customer_name']} | Total: {inv['amount_total']} {inv['currency']} | Date: {inv['invoice_date']}")
            
    except Exception as e:
        print(f"Error listing draft invoices: {e}")

if __name__ == "__main__":
    asyncio.run(main())
