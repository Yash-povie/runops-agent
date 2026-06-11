from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.models import Base

class ShipmentStatus(Base):
    __tablename__ = "shipment_status"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id"))
    tracking_id = Column(String, unique=True, index=True)
    carrier = Column(String) # Delhivery, Shiprocket
    status = Column(String)
    origin = Column(String)
    destination = Column(String)
    estimated_delivery = Column(DateTime)
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())

    business = relationship("BusinessProfile")

class GSTLiability(Base):
    __tablename__ = "gst_liabilities"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id"))
    month = Column(Integer)
    year = Column(Integer)
    total_taxable_value = Column(Float)
    igst = Column(Float)
    cgst = Column(Float)
    sgst = Column(Float)
    status = Column(String) # DRAFT, FILED
    
    business = relationship("BusinessProfile")
