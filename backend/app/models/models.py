"""
Database Models
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.core.database import Base


class DeviceType(str, enum.Enum):
    """Device type enumeration"""
    SWITCH = "switch"
    ROUTER = "router"
    ACCESS_POINT = "access_point"
    FIREWALL = "firewall"
    SERVER = "server"
    OTHER = "other"


class DeviceStatus(str, enum.Enum):
    """Device status enumeration"""
    ONLINE = "online"
    OFFLINE = "offline"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class AlertSeverity(str, enum.Enum):
    """Alert severity enumeration"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class Building(Base):
    """Building model"""
    __tablename__ = "buildings"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    code = Column(String(50), unique=True)  # e.g., "BLK-A", "ENG-1"
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    description = Column(Text)
    floor_count = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    devices = relationship("Device", back_populates="building", cascade="all, delete-orphan")


class Device(Base):
    """Network device model"""
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    device_type = Column(Enum(DeviceType), nullable=False)
    ip_address = Column(String(45), unique=True, nullable=False)  # Support IPv6
    mac_address = Column(String(17))
    model = Column(String(255))
    vendor = Column(String(255))
    location = Column(String(255))  # Room number, floor, etc.
    status = Column(Enum(DeviceStatus), default=DeviceStatus.UNKNOWN)
    is_monitored = Column(Boolean, default=True)
    snmp_enabled = Column(Boolean, default=True)
    snmp_version = Column(String(10), default="2c")
    snmp_community = Column(String(100))
    last_seen = Column(DateTime(timezone=True))
    uptime_seconds = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Foreign keys
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)
    
    # Relationships
    building = relationship("Building", back_populates="devices")
    metrics = relationship("DeviceMetric", back_populates="device", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="device", cascade="all, delete-orphan")


class DeviceMetric(Base):
    """Device metrics (time-series data)"""
    __tablename__ = "device_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Performance metrics
    cpu_usage = Column(Float)  # Percentage
    memory_usage = Column(Float)  # Percentage
    memory_total = Column(Integer)  # Bytes
    memory_used = Column(Integer)  # Bytes
    
    # Network metrics
    traffic_in = Column(Integer)  # Bytes
    traffic_out = Column(Integer)  # Bytes
    bandwidth_in = Column(Float)  # Mbps
    bandwidth_out = Column(Float)  # Mbps
    
    # Status metrics
    ping_latency = Column(Float)  # Milliseconds
    packet_loss = Column(Float)  # Percentage
    error_rate = Column(Float)  # Percentage
    
    # Relationships
    device = relationship("Device", back_populates="metrics")


class Alert(Base):
    """Alert/Alarm model"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    severity = Column(Enum(AlertSeverity), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime(timezone=True))
    resolved_by = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    device = relationship("Device", back_populates="alerts")
