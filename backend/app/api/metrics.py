"""
Metrics API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.models import DeviceMetric
from app.models.schemas import DeviceMetricResponse

router = APIRouter()


@router.get("/device/{device_id}", response_model=List[DeviceMetricResponse])
async def get_device_metrics(
    device_id: int,
    hours: int = 24,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    """Get metrics for a specific device"""
    since = datetime.now() - timedelta(hours=hours)
    
    metrics = (
        db.query(DeviceMetric)
        .filter(DeviceMetric.device_id == device_id)
        .filter(DeviceMetric.timestamp >= since)
        .order_by(desc(DeviceMetric.timestamp))
        .limit(limit)
        .all()
    )
    
    return metrics


@router.get("/device/{device_id}/latest", response_model=DeviceMetricResponse)
async def get_latest_metric(device_id: int, db: Session = Depends(get_db)):
    """Get latest metric for a device"""
    metric = (
        db.query(DeviceMetric)
        .filter(DeviceMetric.device_id == device_id)
        .order_by(desc(DeviceMetric.timestamp))
        .first()
    )
    
    if not metric:
        raise HTTPException(status_code=404, detail="No metrics found for this device")
    
    return metric
