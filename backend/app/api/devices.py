"""
Devices API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.models.models import Device, Building, DeviceStatus
from app.models.schemas import DeviceCreate, DeviceUpdate, DeviceResponse, DeviceMapInfo

router = APIRouter()


@router.get("/", response_model=List[DeviceResponse])
async def get_devices(
    building_id: Optional[int] = None,
    device_type: Optional[str] = None,
    status: Optional[DeviceStatus] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all devices with optional filters"""
    query = db.query(Device)
    
    if building_id:
        query = query.filter(Device.building_id == building_id)
    if device_type:
        query = query.filter(Device.device_type == device_type)
    if status:
        query = query.filter(Device.status == status)
    
    devices = query.offset(skip).limit(limit).all()
    return devices


@router.get("/map", response_model=List[DeviceMapInfo])
async def get_devices_for_map(db: Session = Depends(get_db)):
    """Get all devices with location info for map display"""
    devices = db.query(Device).join(Building).all()
    
    result = []
    for device in devices:
        result.append(DeviceMapInfo(
            id=device.id,
            name=device.name,
            device_type=device.device_type.value,
            status=device.status.value,
            ip_address=device.ip_address,
            building_id=device.building_id,
            building_name=device.building.name,
            latitude=device.building.latitude,
            longitude=device.building.longitude
        ))
    
    return result


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: int, db: Session = Depends(get_db)):
    """Get single device by ID"""
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(device: DeviceCreate, db: Session = Depends(get_db)):
    """Create a new device"""
    # Check if building exists
    building = db.query(Building).filter(Building.id == device.building_id).first()
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    # Check if device with same IP exists
    existing = db.query(Device).filter(Device.ip_address == device.ip_address).first()
    if existing:
        raise HTTPException(status_code=400, detail="Device with this IP address already exists")
    
    db_device = Device(**device.model_dump())
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    
    return db_device


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    device: DeviceUpdate,
    db: Session = Depends(get_db)
):
    """Update device information"""
    db_device = db.query(Device).filter(Device.id == device_id).first()
    if not db_device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    update_data = device.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_device, key, value)
    
    db.commit()
    db.refresh(db_device)
    
    return db_device


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_id: int, db: Session = Depends(get_db)):
    """Delete a device"""
    db_device = db.query(Device).filter(Device.id == device_id).first()
    if not db_device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    db.delete(db_device)
    db.commit()
    return None
