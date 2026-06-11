from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.session import Base

class PermissionLevel(enum.IntEnum):
    LEVEL_1_AUTO = 1
    LEVEL_2_NOTIFY = 2
    LEVEL_3_CONFIRM = 3
    LEVEL_4_ESCALATE = 4

class BusinessProfile(Base):
    __tablename__ = "business_profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    gstin = Column(String, unique=True, index=True)
    bank_details = Column(JSON)
    contact_number = Column(String)
    
    inventory_items = relationship("InventoryItem", back_populates="business")
    suppliers = relationship("Supplier", back_populates="business")
    action_logs = relationship("AgentActionLog", back_populates="business")

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id"))
    sku = Column(String, index=True)
    name = Column(String, nullable=False)
    description = Column(String)
    quantity = Column(Float, default=0.0)
    unit = Column(String) # MT, kg, meters, etc.
    reorder_point = Column(Float)
    warehouse_location = Column(String)

    business = relationship("BusinessProfile", back_populates="inventory_items")

class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id"))
    name = Column(String, nullable=False)
    contact_person = Column(String)
    contact_number = Column(String)
    email = Column(String)
    historical_rates = Column(JSON) # Store recent rates for comparison

    business = relationship("BusinessProfile", back_populates="suppliers")

class AgentActionLog(Base):
    __tablename__ = "agent_action_logs"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    action_type = Column(String) # e.g., "CHECK_INVENTORY", "CREATE_PO"
    details = Column(JSON) # Parameters, outcome
    impact_value = Column(Float) # Monetary value if applicable
    authorized_by = Column(String) # "OWNER" or "AUTO"
    permission_level = Column(SQLEnum(PermissionLevel))

    business = relationship("BusinessProfile", back_populates="action_logs")

# Import Phase 2 models for discovery
from app.db.models_phase2 import ShipmentStatus, GSTLiability
