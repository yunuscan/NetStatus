"""
SNMP Service for Network Device Monitoring
"""
from pysnmp.hlapi import *
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class SNMPService:
    """SNMP operations for network devices"""
    
    # Common SNMP OIDs
    OID_SYS_DESCR = '1.3.6.1.2.1.1.1.0'         # System Description
    OID_SYS_UPTIME = '1.3.6.1.2.1.1.3.0'        # System Uptime
    OID_SYS_NAME = '1.3.6.1.2.1.1.5.0'          # System Name
    OID_IF_NUMBER = '1.3.6.1.2.1.2.1.0'         # Number of interfaces
    
    # CPU and Memory (may vary by device)
    OID_CPU_USAGE = '1.3.6.1.4.1.9.9.109.1.1.1.1.7'  # Cisco CPU usage
    OID_MEMORY_USED = '1.3.6.1.4.1.9.9.48.1.1.1.5'   # Cisco Memory used
    OID_MEMORY_FREE = '1.3.6.1.4.1.9.9.48.1.1.1.6'   # Cisco Memory free
    
    # Interface statistics
    OID_IF_IN_OCTETS = '1.3.6.1.2.1.2.2.1.10'   # Interface input bytes
    OID_IF_OUT_OCTETS = '1.3.6.1.2.1.2.2.1.16'  # Interface output bytes
    OID_IF_IN_ERRORS = '1.3.6.1.2.1.2.2.1.14'   # Interface input errors
    OID_IF_OUT_ERRORS = '1.3.6.1.2.1.2.2.1.20'  # Interface output errors
    
    def __init__(self, community: str = "public", port: int = 161, timeout: int = 5):
        self.community = community
        self.port = port
        self.timeout = timeout
    
    def get_snmp_value(self, ip_address: str, oid: str) -> Optional[Any]:
        """Get single SNMP value"""
        try:
            iterator = getCmd(
                SnmpEngine(),
                CommunityData(self.community),
                UdpTransportTarget((ip_address, self.port), timeout=self.timeout),
                ContextData(),
                ObjectType(ObjectIdentity(oid))
            )
            
            errorIndication, errorStatus, errorIndex, varBinds = next(iterator)
            
            if errorIndication:
                logger.error(f"SNMP Error: {errorIndication}")
                return None
            elif errorStatus:
                logger.error(f"SNMP Error: {errorStatus.prettyPrint()}")
                return None
            else:
                for varBind in varBinds:
                    return varBind[1].prettyPrint()
        
        except Exception as e:
            logger.error(f"SNMP Exception for {ip_address}: {e}")
            return None
    
    def get_system_info(self, ip_address: str) -> Dict[str, Any]:
        """Get system information from device"""
        return {
            "description": self.get_snmp_value(ip_address, self.OID_SYS_DESCR),
            "uptime": self.get_snmp_value(ip_address, self.OID_SYS_UPTIME),
            "name": self.get_snmp_value(ip_address, self.OID_SYS_NAME),
            "interfaces": self.get_snmp_value(ip_address, self.OID_IF_NUMBER)
        }
    
    def get_cpu_usage(self, ip_address: str) -> Optional[float]:
        """Get CPU usage percentage"""
        try:
            value = self.get_snmp_value(ip_address, self.OID_CPU_USAGE)
            return float(value) if value else None
        except:
            return None
    
    def get_memory_info(self, ip_address: str) -> Dict[str, Any]:
        """Get memory information"""
        used = self.get_snmp_value(ip_address, self.OID_MEMORY_USED)
        free = self.get_snmp_value(ip_address, self.OID_MEMORY_FREE)
        
        if used and free:
            try:
                used_bytes = int(used)
                free_bytes = int(free)
                total_bytes = used_bytes + free_bytes
                usage_percent = (used_bytes / total_bytes * 100) if total_bytes > 0 else 0
                
                return {
                    "used": used_bytes,
                    "free": free_bytes,
                    "total": total_bytes,
                    "usage_percent": round(usage_percent, 2)
                }
            except:
                pass
        
        return {"used": None, "free": None, "total": None, "usage_percent": None}
    
    def get_interface_traffic(self, ip_address: str, interface_index: int = 1) -> Dict[str, Any]:
        """Get interface traffic statistics"""
        in_octets = self.get_snmp_value(ip_address, f"{self.OID_IF_IN_OCTETS}.{interface_index}")
        out_octets = self.get_snmp_value(ip_address, f"{self.OID_IF_OUT_OCTETS}.{interface_index}")
        in_errors = self.get_snmp_value(ip_address, f"{self.OID_IF_IN_ERRORS}.{interface_index}")
        out_errors = self.get_snmp_value(ip_address, f"{self.OID_IF_OUT_ERRORS}.{interface_index}")
        
        return {
            "in_bytes": int(in_octets) if in_octets else 0,
            "out_bytes": int(out_octets) if out_octets else 0,
            "in_errors": int(in_errors) if in_errors else 0,
            "out_errors": int(out_errors) if out_errors else 0
        }
    
    def test_connectivity(self, ip_address: str) -> bool:
        """Test if device responds to SNMP"""
        result = self.get_snmp_value(ip_address, self.OID_SYS_DESCR)
        return result is not None
