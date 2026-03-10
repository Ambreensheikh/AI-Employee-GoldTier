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
        customer_id, created = await asyncio.to_thread(
            client.create_customer,
            name="Ali Khan",
            email="ali@test.com",
            phone="03001234567",
            is_company=False
        )
        
        if created:
            print(f"Successfully created customer 'Ali Khan' with ID: {customer_id}")
        else:
            print(f"Customer 'Ali Khan' already exists with ID: {customer_id}")
            
    except Exception as e:
        print(f"Error creating customer: {e}")

if __name__ == "__main__":
    asyncio.run(main())
