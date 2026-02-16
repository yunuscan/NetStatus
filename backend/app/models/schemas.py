"""
Pydantic Schemas for API Requests/Responses
"""
from pydantic import BaseModel, Field, IPvAnyAddress
from typing import Optional, List
from datetime import datetime
from app.models.models import DeviceType, DeviceStatus, AlertSeverity


# Building Schemas
class BuildingBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    code: Optional[str] = Field(None, max_length=50)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    description: Optional[str] = None
    floor_count: int = Field(default=1, ge=1)


class BuildingCreate(BuildingBase):
    pass


class BuildingUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None
    floor_count: Optional[int] = None


class BuildingResponse(BuildingBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
    device_count: int = 0
    online_devices: int = 0
    offline_devices: int = 0
    
    class Config:
        from_attributes = True


# Device Schemas
class DeviceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    device_type: DeviceType
    ip_address: str
    mac_address: Optional[str] = None
    model: Optional[str] = None
    vendor: Optional[str] = None
    location: Optional[str] = None
    is_monitored: bool = True
    snmp_enabled: bool = True
    snmp_version: str = "2c"
    snmp_community: Optional[str] = None


class DeviceCreate(DeviceBase):
    building_id: int


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    device_type: Optional[DeviceType] = None
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    model: Optional[str] = None
    vendor: Optional[str] = None
    location: Optional[str] = None
    is_monitored: Optional[bool] = None
    snmp_enabled: Optional[bool] = None
    building_id: Optional[int] = None


class DeviceResponse(DeviceBase):
    id: int
    status: DeviceStatus
    building_id: int
    last_seen: Optional[datetime]
    uptime_seconds: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Metric Schemas
class DeviceMetricResponse(BaseModel):
    id: int
    device_id: int
    timestamp: datetime
    cpu_usage: Optional[float]
    memory_usage: Optional[float]
    traffic_in: Optional[int]
    traffic_out: Optional[int]
    bandwidth_in: Optional[float]
    bandwidth_out: Optional[float]
    ping_latency: Optional[float]
    packet_loss: Optional[float]
    
    class Config:
        from_attributes = True


# Alert Schemas
class AlertCreate(BaseModel):
    device_id: int
    severity: AlertSeverity
    title: str
    message: str


class AlertResponse(BaseModel):
    id: int
    device_id: int
    severity: AlertSeverity
    title: str
    message: str
    is_resolved: bool
    resolved_at: Optional[datetime]
    resolved_by: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Dashboard Schemas
class DashboardStats(BaseModel):
    total_buildings: int
    total_devices: int
    online_devices: int
    offline_devices: int
    critical_alerts: int
    warning_alerts: int


class DeviceMapInfo(BaseModel):
    """Device info for map markers"""
    id: int
    name: str
    device_type: str
    status: str
    ip_address: str
    building_id: int
    building_name: str
    latitude: float
    longitude: float
