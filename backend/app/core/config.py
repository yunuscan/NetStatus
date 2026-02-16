"""
Core Configuration
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = "postgresql://netstatus:netstatus123@localhost:5432/netstatus_db"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Backend
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # SNMP Configuration
    SNMP_COMMUNITY: str = "public"
    SNMP_PORT: int = 161
    SNMP_TIMEOUT: int = 5
    SNMP_RETRIES: int = 3
    
    # Monitoring Configuration
    DEVICE_CHECK_INTERVAL: int = 30  # seconds
    PING_TIMEOUT: int = 2
    ALERT_THRESHOLD_CPU: int = 90
    ALERT_THRESHOLD_MEMORY: int = 85
    
    # Optional: Zabbix Integration
    ZABBIX_API_URL: Optional[str] = None
    ZABBIX_USERNAME: Optional[str] = None
    ZABBIX_PASSWORD: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
