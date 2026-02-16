"""
Sample data seeder script for testing
Run: python seed_data.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.models.models import Building, Device, DeviceType, DeviceStatus
from datetime import datetime

def seed_data():
    """Seed sample data for Akdeniz University campus"""
    db = SessionLocal()
    
    try:
        # Clear existing data
        print("Clearing existing data...")
        db.query(Device).delete()
        db.query(Building).delete()
        db.commit()
        
        # Sample buildings at Akdeniz University (approximate coordinates)
        buildings_data = [
            {
                "name": "Mühendislik Fakültesi",
                "code": "MUH-A",
                "latitude": 36.8969,
                "longitude": 30.7133,
                "description": "Ana mühendislik binası",
                "floor_count": 5
            },
            {
                "name": "Fen Fakültesi",
                "code": "FEN-B",
                "latitude": 36.8975,
                "longitude": 30.7140,
                "description": "Fen bilimleri binası",
                "floor_count": 4
            },
            {
                "name": "İktisadi ve İdari Bilimler Fakültesi",
                "code": "IIB-C",
                "latitude": 36.8965,
                "longitude": 30.7125,
                "description": "İktisat ve işletme binası",
                "floor_count": 6
            },
            {
                "name": "Kütüphane",
                "code": "KTP-D",
                "latitude": 36.8980,
                "longitude": 30.7135,
                "description": "Merkez kütüphane",
                "floor_count": 3
            },
            {
                "name": "Rektörlük Binası",
                "code": "REK-E",
                "latitude": 36.8960,
                "longitude": 30.7130,
                "description": "İdari binalar",
                "floor_count": 4
            }
        ]
        
        print("Creating buildings...")
        buildings = []
        for building_data in buildings_data:
            building = Building(**building_data)
            db.add(building)
            buildings.append(building)
        
        db.commit()
        print(f"Created {len(buildings)} buildings")
        
        # Sample devices for each building
        print("Creating devices...")
        device_count = 0
        
        for i, building in enumerate(buildings):
            # Each building gets different types of devices
            devices_data = [
                {
                    "name": f"{building.code}-SW-Core",
                    "device_type": DeviceType.SWITCH,
                    "ip_address": f"10.0.{i+1}.1",
                    "model": "Cisco Catalyst 9300",
                    "vendor": "Cisco",
                    "location": "Server Room",
                    "status": DeviceStatus.ONLINE,
                    "snmp_enabled": True,
                    "snmp_community": "public"
                },
                {
                    "name": f"{building.code}-SW-Floor1",
                    "device_type": DeviceType.SWITCH,
                    "ip_address": f"10.0.{i+1}.10",
                    "model": "Cisco Catalyst 2960",
                    "vendor": "Cisco",
                    "location": "1st Floor",
                    "status": DeviceStatus.ONLINE,
                    "snmp_enabled": True
                },
                {
                    "name": f"{building.code}-SW-Floor2",
                    "device_type": DeviceType.SWITCH,
                    "ip_address": f"10.0.{i+1}.20",
                    "model": "Cisco Catalyst 2960",
                    "vendor": "Cisco",
                    "location": "2nd Floor",
                    "status": DeviceStatus.ONLINE if i % 2 == 0 else DeviceStatus.OFFLINE,
                    "snmp_enabled": True
                },
                {
                    "name": f"{building.code}-AP-01",
                    "device_type": DeviceType.ACCESS_POINT,
                    "ip_address": f"10.0.{i+1}.100",
                    "model": "Cisco Aironet 3800",
                    "vendor": "Cisco",
                    "location": "1st Floor Corridor",
                    "status": DeviceStatus.ONLINE,
                    "snmp_enabled": True
                },
                {
                    "name": f"{building.code}-AP-02",
                    "device_type": DeviceType.ACCESS_POINT,
                    "ip_address": f"10.0.{i+1}.101",
                    "model": "Cisco Aironet 3800",
                    "vendor": "Cisco",
                    "location": "2nd Floor Corridor",
                    "status": DeviceStatus.ONLINE,
                    "snmp_enabled": True
                },
                {
                    "name": f"{building.code}-Router",
                    "device_type": DeviceType.ROUTER,
                    "ip_address": f"10.0.{i+1}.254",
                    "model": "Cisco ISR 4321",
                    "vendor": "Cisco",
                    "location": "Server Room",
                    "status": DeviceStatus.WARNING if i == 2 else DeviceStatus.ONLINE,
                    "snmp_enabled": True
                }
            ]
            
            for device_data in devices_data:
                device = Device(**device_data, building_id=building.id)
                db.add(device)
                device_count += 1
        
        db.commit()
        print(f"Created {device_count} devices")
        
        print("\n✅ Sample data seeded successfully!")
        print(f"   Buildings: {len(buildings)}")
        print(f"   Devices: {device_count}")
        print("\nYou can now start the application and see the data on the map.")
        
    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🌱 Seeding sample data for Akdeniz University Network Monitoring System...\n")
    seed_data()
