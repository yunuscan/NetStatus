"""
Buildings API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.models import Building, Device, DeviceStatus
from app.models.schemas import BuildingCreate, BuildingUpdate, BuildingResponse

router = APIRouter()


@router.get("/", response_model=List[BuildingResponse])
async def get_buildings(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all buildings with device counts"""
    buildings = db.query(Building).offset(skip).limit(limit).all()
    
    result = []
    for building in buildings:
        device_count = len(building.devices)
        online_count = sum(1 for d in building.devices if d.status == DeviceStatus.ONLINE)
        offline_count = device_count - online_count
        
        building_dict = {
            "id": building.id,
            "name": building.name,
            "code": building.code,
            "latitude": building.latitude,
            "longitude": building.longitude,
            "description": building.description,
            "floor_count": building.floor_count,
            "created_at": building.created_at,
            "updated_at": building.updated_at,
            "device_count": device_count,
            "online_devices": online_count,
            "offline_devices": offline_count
        }
        result.append(BuildingResponse(**building_dict))
    
    return result


@router.get("/{building_id}", response_model=BuildingResponse)
async def get_building(building_id: int, db: Session = Depends(get_db)):
    """Get single building by ID"""
    building = db.query(Building).filter(Building.id == building_id).first()
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    device_count = len(building.devices)
    online_count = sum(1 for d in building.devices if d.status == DeviceStatus.ONLINE)
    
    return BuildingResponse(
        **building.__dict__,
        device_count=device_count,
        online_devices=online_count,
        offline_devices=device_count - online_count
    )


@router.post("/", response_model=BuildingResponse, status_code=status.HTTP_201_CREATED)
async def create_building(building: BuildingCreate, db: Session = Depends(get_db)):
    """Create a new building"""
    # Check if building with same name exists
    existing = db.query(Building).filter(Building.name == building.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Building with this name already exists")
    
    db_building = Building(**building.model_dump())
    db.add(db_building)
    db.commit()
    db.refresh(db_building)
    
    return BuildingResponse(**db_building.__dict__, device_count=0, online_devices=0, offline_devices=0)


@router.put("/{building_id}", response_model=BuildingResponse)
async def update_building(
    building_id: int,
    building: BuildingUpdate,
    db: Session = Depends(get_db)
):
    """Update building information"""
    db_building = db.query(Building).filter(Building.id == building_id).first()
    if not db_building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    update_data = building.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_building, key, value)
    
    db.commit()
    db.refresh(db_building)
    
    device_count = len(db_building.devices)
    online_count = sum(1 for d in db_building.devices if d.status == DeviceStatus.ONLINE)
    
    return BuildingResponse(
        **db_building.__dict__,
        device_count=device_count,
        online_devices=online_count,
        offline_devices=device_count - online_count
    )


@router.delete("/{building_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_building(building_id: int, db: Session = Depends(get_db)):
    """Delete a building"""
    db_building = db.query(Building).filter(Building.id == building_id).first()
    if not db_building:
        raise HTTPException(status_code=404, detail="Building not found")
    
    # Check if building has devices
    if len(db_building.devices) > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete building with devices. Remove devices first."
        )
    
    db.delete(db_building)
    db.commit()
    return None
