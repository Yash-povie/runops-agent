import asyncio
from sqlalchemy import select
from app.db.session import async_session_local
from app.db.models import InventoryItem
from app.agent.tools import send_whatsapp_message

class ReorderMonitorService:
    @staticmethod
    async def check_all_inventory():
        """
        Background task to check stock levels against reorder points
        and proactively alert the business owner.
        """
        async with async_session_local() as db:
            query = select(InventoryItem).where(InventoryItem.quantity < InventoryItem.reorder_point)
            result = await db.execute(query)
            low_stock_items = result.scalars().all()
            
            for item in low_stock_items:
                alert_msg = (
                    f"⚠️ *LOW STOCK ALERT*\n"
                    f"Item: {item.name} ({item.sku})\n"
                    f"Current Stock: {item.quantity} {item.unit}\n"
                    f"Reorder Point: {item.reorder_point} {item.unit}\n"
                    f"Location: {item.warehouse_location}\n\n"
                    f"Should I find a supplier for this?"
                )
                # In a real app, we'd fetch the owner's WhatsApp number
                # await send_whatsapp_message(to_number="OWNER_PHONE", message=alert_msg)
                print(f"Proactive Alert: {alert_msg}")

    @staticmethod
    async def start_scheduler():
        """
        Simple loop to simulate a cron job every 6 hours.
        """
        while True:
            await ReorderMonitorService.check_all_inventory()
            await asyncio.sleep(21600) # 6 hours

reorder_monitor = ReorderMonitorService()
