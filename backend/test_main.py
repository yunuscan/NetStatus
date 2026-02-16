"""
Test Version - Simple FastAPI Backend
SQLite database, no Redis, no SNMP
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional
import json

# FastAPI app
app = FastAPI(
    title="Akdeniz University Network Monitoring API (Test)",
    version="1.0.0-test"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SQLite Database (in-memory for testing)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class Building(Base):
    __tablename__ = "buildings"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    description = Column(String)
    floor_count = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.now)

class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    ip_address = Column(String, unique=True, nullable=False)
    model = Column(String)
    vendor = Column(String)
    location = Column(String)
    status = Column(String, default="online")
    building_id = Column(Integer, nullable=False)
    is_monitored = Column(Boolean, default=True)
    last_seen = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Schemas
class BuildingResponse(BaseModel):
    id: int
    name: str
    code: Optional[str] = None
    latitude: float
    longitude: float
    description: Optional[str] = None
    floor_count: int
    device_count: int = 0
    online_devices: int = 0
    offline_devices: int = 0
    
    class Config:
        from_attributes = True

class DeviceResponse(BaseModel):
    id: int
    name: str
    device_type: str
    ip_address: str
    model: Optional[str] = None
    vendor: Optional[str] = None
    location: Optional[str] = None
    status: str
    building_id: int
    is_monitored: bool
    last_seen: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class DeviceMapInfo(BaseModel):
    id: int
    name: str
    device_type: str
    status: str
    ip_address: str
    building_id: int
    building_name: str
    latitude: float
    longitude: float

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize with sample data
def init_db():
    db = SessionLocal()
    
    # Check if data exists
    if db.query(Building).count() > 0:
        db.close()
        return
    
    print("📊 Initializing database with sample data...")
    
    # Buildings
    buildings_data = [
        {"name": "Mühendislik Fakültesi", "code": "MUH-A", "latitude": 36.8969, "longitude": 30.7133, "floor_count": 5},
        {"name": "Fen Fakültesi", "code": "FEN-B", "latitude": 36.8975, "longitude": 30.7140, "floor_count": 4},
        {"name": "İİBF", "code": "IIB-C", "latitude": 36.8965, "longitude": 30.7125, "floor_count": 6},
        {"name": "Kütüphane", "code": "KTP-D", "latitude": 36.8980, "longitude": 30.7135, "floor_count": 3},
        {"name": "Rektörlük", "code": "REK-E", "latitude": 36.8960, "longitude": 30.7130, "floor_count": 4},
    ]
    
    buildings = []
    for b in buildings_data:
        building = Building(**b)
        db.add(building)
        buildings.append(building)
    db.commit()
    
    # Devices
    device_count = 0
    for i, building in enumerate(buildings):
        db.refresh(building)
        devices_data = [
            {"name": f"{building.code}-SW-Core", "device_type": "switch", "ip_address": f"10.0.{i+1}.1", 
             "model": "Cisco Catalyst 9300", "vendor": "Cisco", "location": "Server Room", 
             "status": "online", "building_id": building.id},
            {"name": f"{building.code}-SW-Floor1", "device_type": "switch", "ip_address": f"10.0.{i+1}.10",
             "model": "Cisco Catalyst 2960", "vendor": "Cisco", "location": "1st Floor",
             "status": "online", "building_id": building.id},
            {"name": f"{building.code}-AP-01", "device_type": "access_point", "ip_address": f"10.0.{i+1}.100",
             "model": "Cisco Aironet", "vendor": "Cisco", "location": "1st Floor",
             "status": "online" if i % 2 == 0 else "offline", "building_id": building.id},
            {"name": f"{building.code}-Router", "device_type": "router", "ip_address": f"10.0.{i+1}.254",
             "model": "Cisco ISR", "vendor": "Cisco", "location": "Server Room",
             "status": "warning" if i == 2 else "online", "building_id": building.id},
        ]
        
        for d in devices_data:
            device = Device(**d)
            db.add(device)
            device_count += 1
    
    db.commit()
    print(f"✅ Created {len(buildings)} buildings and {device_count} devices")
    db.close()

# Endpoints
@app.get("/")
async def root():
    return {
        "message": "Akdeniz University Network Monitoring API (Test Mode)",
        "version": "1.0.0-test",
        "docs": "/docs",
        "mode": "SQLite in-memory (no Docker required)"
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "monitoring_active": False, "mode": "test"}

from fastapi import Depends
from sqlalchemy.orm import Session

@app.get("/api/buildings", response_model=List[BuildingResponse])
async def get_buildings(db: Session = Depends(get_db)):
    buildings = db.query(Building).all()
    result = []
    for b in buildings:
        devices = db.query(Device).filter(Device.building_id == b.id).all()
        device_count = len(devices)
        online_count = sum(1 for d in devices if d.status == "online")
        result.append(BuildingResponse(
            id=b.id, name=b.name, code=b.code, latitude=b.latitude,
            longitude=b.longitude, description=b.description, floor_count=b.floor_count,
            device_count=device_count, online_devices=online_count,
            offline_devices=device_count - online_count
        ))
    return result

@app.get("/api/devices", response_model=List[DeviceResponse])
async def get_devices(db: Session = Depends(get_db)):
    devices = db.query(Device).all()
    return devices

@app.get("/api/devices/map", response_model=List[DeviceMapInfo])
async def get_devices_map(db: Session = Depends(get_db)):
    devices = db.query(Device).all()
    result = []
    for d in devices:
        building = db.query(Building).filter(Building.id == d.building_id).first()
        if building:
            result.append(DeviceMapInfo(
                id=d.id, name=d.name, device_type=d.device_type,
                status=d.status, ip_address=d.ip_address,
                building_id=building.id, building_name=building.name,
                latitude=building.latitude, longitude=building.longitude
            ))
    return result

@app.get("/api/alerts")
async def get_alerts():
    return []  # Empty for test

@app.get("/api/metrics/device/{device_id}")
async def get_metrics(device_id: int):
    return []  # Empty for test

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
