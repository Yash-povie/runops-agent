from langchain_core.tools import tool
from typing import List, Dict, Any, Optional
from app.db.session import async_session_local
from app.db.models import InventoryItem, Supplier, PermissionLevel
from sqlalchemy import select
from app.services.audit import AgentActionService

@tool
async def get_inventory_levels(business_id: int, sku_filter: Optional[str] = None):
    """
    Fetch current inventory levels for a business, optionally filtered by SKU.
    """
    async with async_session_local() as db:
        query = select(InventoryItem).where(InventoryItem.business_id == business_id)
        if sku_filter:
            query = query.where(InventoryItem.sku == sku_filter)
        
        result = await db.execute(query)
        items = result.scalars().all()
        
        # Log the action
        await AgentActionService.log_action(
            db=db,
            business_id=business_id,
            action_type="GET_INVENTORY",
            details={"sku_filter": sku_filter},
            permission_level=PermissionLevel.LEVEL_1_AUTO
        )
        
        return [
            {
                "sku": item.sku,
                "name": item.name,
                "quantity": item.quantity,
                "unit": item.unit,
                "reorder_point": item.reorder_point,
                "warehouse": item.warehouse_location
            }
            for item in items
        ]

@tool
async def create_purchase_order(business_id: int, supplier_id: int, items: List[Dict[str, Any]], delivery_date: str):
    """
    Create a purchase order for a list of items from a specific supplier.
    Items should be a list of dicts with 'sku' and 'quantity'.
    """
    async with async_session_local() as db:
        # In a real implementation, this would call Zoho/Tally APIs
        # For now, we log the intent and simulate a success
        
        impact_value = 0.0 # Calculate based on historical rates in real app
        
        # Log the action
        await AgentActionService.log_action(
            db=db,
            business_id=business_id,
            action_type="CREATE_PO",
            details={
                "supplier_id": supplier_id,
                "items": items,
                "delivery_date": delivery_date
            },
            impact_value=impact_value,
            permission_level=PermissionLevel.LEVEL_3_CONFIRM # Requires confirmation
        )
        
        return {
            "status": "PO_DRAFTED",
            "message": f"Purchase order drafted for supplier {supplier_id}. Waiting for confirmation.",
            "po_details": {
                "supplier_id": supplier_id,
                "items": items,
                "delivery_date": delivery_date
            }
        }

@tool
async def sync_tally_data(business_id: int):
    """
    Sync inventory and ledger data from the local Tally ERP instance.
    """
    # This would use Tally XML Gateway
    return {"status": "SUCCESS", "message": "Tally data synced successfully."}

@tool
async def send_whatsapp_message(to_number: str, message: str):
    """
    Send a WhatsApp message to a customer or supplier.
    """
    # This would call Meta Cloud API
    return {"status": "SENT", "to": to_number}

@tool
async def book_shipment(business_id: int, from_location: str, to_location: str, weight_kg: float, carrier: str = "Delhivery"):
    """
    Book a shipment via a logistics carrier like Delhivery or Shiprocket.
    """
    # Real implementation would call carrier REST APIs
    tracking_id = f"TRK-{carrier.upper()}-12345"
    
    async with async_session_local() as db:
        await AgentActionService.log_action(
            db=db,
            business_id=business_id,
            action_type="BOOK_SHIPMENT",
            details={
                "carrier": carrier,
                "from": from_location,
                "to": to_location,
                "weight": weight_kg,
                "tracking_id": tracking_id
            },
            permission_level=PermissionLevel.LEVEL_2_NOTIFY
        )
    
    return {
        "status": "SHIPMENT_BOOKED",
        "carrier": carrier,
        "tracking_id": tracking_id,
        "estimated_delivery": "2026-05-10"
    }

@tool
async def get_gst_liability(business_id: int, month: int, year: int):
    """
    Calculate and fetch the GST liability for a specific month and year.
    """
    # Real implementation would aggregate invoices from Tally/Zoho
    return {
        "month": month,
        "year": year,
        "taxable_value": 1500000.0,
        "igst": 270000.0,
        "cgst": 0.0,
        "sgst": 0.0,
        "total_liability": 270000.0,
        "status": "DRAFT"
    }

@tool
async def search_indiamart_suppliers(query: str, city: Optional[str] = None):
    """
    Search for new suppliers on IndiaMART based on a product query and optional city.
    Returns a list of potential suppliers with their contact info and products.
    """
    # Real implementation would call IndiaMART Seller API
    return [
        {
            "supplier_name": "Aggarwal Textiles",
            "city": city or "Surat",
            "product": query,
            "rating": 4.5,
            "contact_link": "https://www.indiamart.com/aggarwal-textiles/"
        },
        {
            "supplier_name": "Bharat Traders",
            "city": city or "Ahmedabad",
            "product": query,
            "rating": 4.2,
            "contact_link": "https://www.indiamart.com/bharat-traders/"
        }
    ]

@tool
async def suggest_inventory_transfer(business_id: int, sku: str):
    """
    Check stock for a specific SKU across all warehouse locations and suggest 
    transfers if one location is low and another is overstocked.
    """
    async with async_session_local() as db:
        query = select(InventoryItem).where(InventoryItem.business_id == business_id, InventoryItem.sku == sku)
        result = await db.execute(query)
        locations = result.scalars().all()
        
        if len(locations) < 2:
            return {"status": "NO_TRANSFER_POSSIBLE", "message": "SKU not found in multiple locations."}
        
        # Simple logic: find highest and lowest
        sorted_locs = sorted(locations, key=lambda x: x.quantity)
        low = sorted_locs[0]
        high = sorted_locs[-1]
        
        if high.quantity > high.reorder_point * 2 and low.quantity < low.reorder_point:
            transfer_qty = (high.quantity - high.reorder_point) / 2
            return {
                "status": "TRANSFER_SUGGESTED",
                "from_warehouse": high.warehouse_location,
                "to_warehouse": low.warehouse_location,
                "sku": sku,
                "quantity": transfer_qty,
                "reason": f"Warehouse {high.warehouse_location} has surplus while {low.warehouse_location} is below reorder point."
            }
        
        return {"status": "BALANCED", "message": "Inventory is balanced across locations."}

@tool
async def collect_payment(business_id: int, customer_name: str, amount: float, reason: str):
    """
    Generate a Razorpay payment link and send it to a customer for collection.
    """
    # Real implementation would call Razorpay API
    payment_link = f"https://rzp.io/i/runops_{business_id}_test"
    
    async with async_session_local() as db:
        await AgentActionService.log_action(
            db=db,
            business_id=business_id,
            action_type="COLLECT_PAYMENT",
            details={
                "customer": customer_name,
                "amount": amount,
                "reason": reason,
                "link": payment_link
            },
            impact_value=amount,
            permission_level=PermissionLevel.LEVEL_2_NOTIFY
        )
        
    return {
        "status": "PAYMENT_LINK_CREATED",
        "link": payment_link,
        "message": f"Payment link for ₹{amount} generated for {customer_name}."
    }

@tool
async def sync_busy_data(business_id: int):
    """
    Sync inventory and transaction data from Busy Accounting Software.
    """
    # This would use the ODBC/COM bridge as per blueprint
    return {"status": "SUCCESS", "message": "Busy ERP data synced successfully."}

@tool
async def query_action_logs(business_id: int, days_back: int = 7):
    """
    Query the agent's action history to answer the owner's question: "What did you do last week?"
    """
    from sqlalchemy import select, desc
    from datetime import datetime, timedelta
    
    async with async_session_local() as db:
        since_date = datetime.now() - timedelta(days=days_back)
        query = select(AgentActionLog).where(
            AgentActionLog.business_id == business_id,
            AgentActionLog.timestamp >= since_date
        ).order_by(desc(AgentActionLog.timestamp))
        
        result = await db.execute(query)
        logs = result.scalars().all()
        
        return [
            {
                "time": log.timestamp.strftime("%Y-%m-%d %H:%M"),
                "action": log.action_type,
                "details": log.details,
                "authorized": log.authorized_by
            }
            for log in logs
        ]

tools = [
    get_inventory_levels, 
    create_purchase_order, 
    sync_tally_data, 
    sync_busy_data,
    send_whatsapp_message,
    book_shipment,
    get_gst_liability,
    search_indiamart_suppliers,
    suggest_inventory_transfer,
    collect_payment,
    query_action_logs
]
