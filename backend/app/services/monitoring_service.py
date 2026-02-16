"""
Network Monitoring Service
Performs periodic checks on network devices
"""
import asyncio
import logging
from datetime import datetime
from typing import Optional
from icmplib import ping as icmp_ping
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.config import settings
from app.models.models import Device, DeviceMetric, Alert, DeviceStatus, AlertSeverity
from app.services.snmp_service import SNMPService
from app.services.websocket_manager import WebSocketManager

logger = logging.getLogger(__name__)


class MonitoringService:
    """Background service for monitoring network devices"""
    
    def __init__(self, ws_manager: WebSocketManager):
        self.ws_manager = ws_manager
        self.snmp_service = SNMPService(
            community=settings.SNMP_COMMUNITY,
            port=settings.SNMP_PORT,
            timeout=settings.SNMP_TIMEOUT
        )
        self.is_running = False
        self.task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start monitoring service"""
        if not self.is_running:
            self.is_running = True
            self.task = asyncio.create_task(self._monitoring_loop())
            logger.info("Monitoring service started")
    
    async def stop(self):
        """Stop monitoring service"""
        self.is_running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("Monitoring service stopped")
    
    async def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.is_running:
            try:
                logger.info("Starting device monitoring cycle...")
                await self._check_all_devices()
                await asyncio.sleep(settings.DEVICE_CHECK_INTERVAL)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(10)
    
    async def _check_all_devices(self):
        """Check status of all monitored devices"""
        db = SessionLocal()
        try:
            devices = db.query(Device).filter(Device.is_monitored == True).all()
            logger.info(f"Checking {len(devices)} devices...")
            
            for device in devices:
                await self._check_device(db, device)
            
            db.commit()
        except Exception as e:
            logger.error(f"Error checking devices: {e}")
            db.rollback()
        finally:
            db.close()
    
    async def _check_device(self, db: Session, device: Device):
        """Check single device status"""
        try:
            # 1. Ping test
            ping_result = await self._ping_device(device.ip_address)
            
            old_status = device.status
            new_status = DeviceStatus.ONLINE if ping_result["is_alive"] else DeviceStatus.OFFLINE
            
            # 2. Get SNMP data if online and SNMP is enabled
            metrics_data = {
                "device_id": device.id,
                "timestamp": datetime.now(),
                "ping_latency": ping_result["latency"],
                "packet_loss": ping_result["packet_loss"]
            }
            
            if new_status == DeviceStatus.ONLINE and device.snmp_enabled:
                snmp_data = await self._get_snmp_metrics(device.ip_address)
                metrics_data.update(snmp_data)
                
                # Check for warnings
                if snmp_data.get("cpu_usage", 0) > settings.ALERT_THRESHOLD_CPU:
                    new_status = DeviceStatus.WARNING
                    await self._create_alert(
                        db, device.id, AlertSeverity.WARNING,
                        "High CPU Usage",
                        f"CPU usage is {snmp_data['cpu_usage']}%"
                    )
                
                if snmp_data.get("memory_usage", 0) > settings.ALERT_THRESHOLD_MEMORY:
                    new_status = DeviceStatus.WARNING
                    await self._create_alert(
                        db, device.id, AlertSeverity.WARNING,
                        "High Memory Usage",
                        f"Memory usage is {snmp_data['memory_usage']}%"
                    )
            
            # 3. Update device status
            device.status = new_status
            device.last_seen = datetime.now() if new_status == DeviceStatus.ONLINE else device.last_seen
            
            # 4. Save metrics
            metric = DeviceMetric(**metrics_data)
            db.add(metric)
            
            # 5. Create alert if status changed
            if old_status != new_status:
                if new_status == DeviceStatus.OFFLINE:
                    await self._create_alert(
                        db, device.id, AlertSeverity.CRITICAL,
                        "Device Offline",
                        f"Device {device.name} is not responding to ping"
                    )
                elif new_status == DeviceStatus.ONLINE and old_status == DeviceStatus.OFFLINE:
                    await self._create_alert(
                        db, device.id, AlertSeverity.INFO,
                        "Device Online",
                        f"Device {device.name} is back online"
                    )
            
            # 6. Send WebSocket update
            await self.ws_manager.send_device_update(
                device.id,
                new_status.value,
                {
                    "timestamp": datetime.now().isoformat(),
                    "metrics": metrics_data
                }
            )
            
            logger.info(f"Device {device.name} ({device.ip_address}): {new_status.value}")
            
        except Exception as e:
            logger.error(f"Error checking device {device.name}: {e}")
    
    async def _ping_device(self, ip_address: str) -> dict:
        """Ping device and get latency"""
        try:
            result = icmp_ping(ip_address, count=3, timeout=settings.PING_TIMEOUT, privileged=False)
            return {
                "is_alive": result.is_alive,
                "latency": result.avg_rtt if result.is_alive else None,
                "packet_loss": result.packet_loss
            }
        except Exception as e:
            logger.error(f"Ping error for {ip_address}: {e}")
            return {"is_alive": False, "latency": None, "packet_loss": 100}
    
    async def _get_snmp_metrics(self, ip_address: str) -> dict:
        """Get SNMP metrics from device"""
        try:
            # Run SNMP queries in thread pool (SNMP is synchronous)
            loop = asyncio.get_event_loop()
            
            cpu_usage = await loop.run_in_executor(None, self.snmp_service.get_cpu_usage, ip_address)
            memory_info = await loop.run_in_executor(None, self.snmp_service.get_memory_info, ip_address)
            traffic_info = await loop.run_in_executor(None, self.snmp_service.get_interface_traffic, ip_address, 1)
            
            return {
                "cpu_usage": cpu_usage,
                "memory_usage": memory_info.get("usage_percent"),
                "memory_total": memory_info.get("total"),
                "memory_used": memory_info.get("used"),
                "traffic_in": traffic_info.get("in_bytes"),
                "traffic_out": traffic_info.get("out_bytes")
            }
        except Exception as e:
            logger.error(f"SNMP error for {ip_address}: {e}")
            return {}
    
    async def _create_alert(self, db: Session, device_id: int, severity: AlertSeverity, title: str, message: str):
        """Create new alert"""
        # Check if similar unresolved alert exists
        existing = db.query(Alert).filter(
            Alert.device_id == device_id,
            Alert.title == title,
            Alert.is_resolved == False
        ).first()
        
        if not existing:
            alert = Alert(
                device_id=device_id,
                severity=severity,
                title=title,
                message=message
            )
            db.add(alert)
            db.flush()
            
            # Send WebSocket notification
            await self.ws_manager.send_alert({
                "id": alert.id,
                "device_id": device_id,
                "severity": severity.value,
                "title": title,
                "message": message,
                "created_at": alert.created_at.isoformat()
            })
