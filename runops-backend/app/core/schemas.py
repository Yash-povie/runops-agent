from pydantic import BaseModel
from typing import List, Optional

class InventorySchema(BaseModel):
    sku: str
    name: str
    quantity: float
    unit: str
    reorder_point: float
    warehouse: str

class POSchema(BaseModel):
    supplier_id: int
    items: List[dict]
    delivery_date: str

class ShipmentSchema(BaseModel):
    tracking_id: str
    carrier: str
    status: str
    estimated_delivery: Optional[str]

class GSTSchema(BaseModel):
    month: int
    year: int
    total_liability: float
    status: str
