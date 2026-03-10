import os
import asyncio
import shutil
from pathlib import Path
from dotenv import load_dotenv
from backend.mcp_servers.odoo.odoo_client import OdooClient
from backend.utils.frontmatter import extract_frontmatter, update_frontmatter
from backend.utils.timestamps import now_iso

async def main():
    load_dotenv()
    
    vault_path = os.getenv("VAULT_PATH", "./vault")
    approval_file = Path(vault_path) / "Approved" / "ODOO_INVOICE_2026-02-22_E2E.md"
    done_dir = Path(vault_path) / "Done"
    
    if not approval_file.exists():
        print(f"Error: Approval file {approval_file} not found.")
        return

    # Extract details from frontmatter
    content = approval_file.read_text(encoding="utf-8")
    frontmatter, _ = extract_frontmatter(content)
    
    customer_id = frontmatter.get("customer_id")
    invoice_date = frontmatter.get("invoice_date")
    lines = frontmatter.get("lines")
    
    if not all([customer_id, invoice_date, lines]):
        print("Error: Missing required fields in frontmatter.")
        return

    # Initialize OdooClient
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
        # Create Invoice
        invoice_id, invoice_ref = await asyncio.to_thread(
            client.create_invoice,
            customer_id=customer_id,
            invoice_date=invoice_date,
            lines=lines
        )
        
        print(f"Successfully created invoice {invoice_ref} (ID: {invoice_id})")
        
        # Update frontmatter
        update_frontmatter(
            approval_file,
            {
                "status": "done",
                "odoo_invoice_id": invoice_id,
                "odoo_invoice_ref": invoice_ref,
                "completed_at": now_iso()
            }
        )
        
        # Move to Done
        done_dir.mkdir(parents=True, exist_ok=True)
        dest = done_dir / approval_file.name
        shutil.move(str(approval_file), str(dest))
        print(f"Moved {approval_file.name} to {done_dir}")
            
    except Exception as e:
        print(f"Error executing invoice creation: {e}")

if __name__ == "__main__":
    asyncio.run(main())
