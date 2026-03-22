from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Boolean
from sqlalchemy.sql import func
from app.infra.database import Base

class ApiRequestLog(Base):
    __tablename__ = "api_request_logs"

    id = Column(Integer, primary_key=True, index=True)
    endpoint = Column(String, index=True)
    method = Column(String)
    query_params = Column(JSON)
    client_ip = Column(String)
    response_status = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class CalculationResult(Base):
    __tablename__ = "calculation_results"

    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String, unique=True, index=True) # e.g., "panchang:2025-01-01:28.6:-77.2:Asia/Kolkata"
    result_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))

class EphemerisMetadata(Base):
    __tablename__ = "ephemeris_metadata"

    id = Column(Integer, primary_key=True, index=True)
    version = Column(String, index=True) # e.g., "swe_2.10"
    file_used = Column(String)           # e.g., "sepl_18.se1"
    last_verified = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
