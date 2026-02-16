# Akdeniz Üniversitesi Network Monitoring System - Architecture Overview

## 📐 System Components

### 1. Frontend Layer (React + TypeScript)
```
frontend/
├── src/
│   ├── components/
│   │   ├── Layout.tsx           # Main layout with navigation
│   │   └── CampusMap.tsx        # Interactive Leaflet map
│   ├── pages/
│   │   ├── Dashboard.tsx        # Main dashboard with stats
│   │   ├── DeviceList.tsx       # Device management
│   │   └── AlertsPage.tsx       # Alert management
│   ├── services/
│   │   └── api.ts               # API client (axios)
│   ├── hooks/
│   │   └── useWebSocket.ts      # WebSocket hook
│   ├── types.ts                 # TypeScript interfaces
│   └── config.ts                # Configuration
```

**Technologies:**
- React 18 with TypeScript
- Leaflet.js for mapping
- Socket.IO Client for real-time updates
- Tailwind CSS for styling
- Axios for HTTP requests

### 2. Backend Layer (FastAPI + Python)
```
backend/
├── app/
│   ├── api/                     # API endpoints
│   │   ├── buildings.py         # Building CRUD
│   │   ├── devices.py           # Device CRUD
│   │   ├── alerts.py            # Alert management
│   │   └── metrics.py           # Metrics queries
│   ├── core/
│   │   ├── config.py            # Settings
│   │   └── database.py          # DB connection
│   ├── models/
│   │   ├── models.py            # SQLAlchemy models
│   │   └── schemas.py           # Pydantic schemas
│   ├── services/
│   │   ├── monitoring_service.py    # Device monitoring
│   │   ├── snmp_service.py          # SNMP operations
│   │   └── websocket_manager.py     # WebSocket handler
│   └── main.py                  # FastAPI app
└── scripts/
    └── seed_data.py             # Sample data seeder
```

**Technologies:**
- FastAPI for REST API
- SQLAlchemy ORM
- Pydantic for validation
- pysnmp for SNMP
- icmplib for ping
- APScheduler for background tasks

### 3. Data Layer
```
PostgreSQL + TimescaleDB
├── buildings              # Building information
├── devices               # Network devices
├── device_metrics        # Time-series metrics (hypertable)
└── alerts                # Alert history
```

**Redis Cache:**
- Real-time device status
- WebSocket session management
- API response caching

### 4. Network Monitoring
```
Monitoring Service
├── Ping Monitor          # ICMP checks every 30s
├── SNMP Collector        # CPU, Memory, Traffic
└── Alert Generator       # Auto-generate alerts
```

## 🔄 Data Flow

### 1. Device Status Update Flow
```
Network Device (SNMP/Ping)
    ↓
Monitoring Service (Background Task)
    ↓
PostgreSQL (Save Metrics) + Redis (Cache Status)
    ↓
WebSocket Manager (Broadcast Update)
    ↓
Frontend (Update UI)
```

### 2. API Request Flow
```
Frontend (API Call)
    ↓
Nginx (Reverse Proxy)
    ↓
FastAPI (Endpoint Handler)
    ↓
Database (Query)
    ↓
Pydantic (Serialize Response)
    ↓
Frontend (Display Data)
```

### 3. Real-time Alert Flow
```
Device Problem Detected
    ↓
Create Alert (Database)
    ↓
WebSocket Broadcast
    ↓
Frontend Alert Panel (Toast Notification)
```

## 🗄️ Database Schema

### Buildings Table
```sql
CREATE TABLE buildings (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    code VARCHAR(50),
    latitude FLOAT NOT NULL,
    longitude FLOAT NOT NULL,
    description TEXT,
    floor_count INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);
```

### Devices Table
```sql
CREATE TABLE devices (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    device_type ENUM('switch','router','access_point','firewall','server','other'),
    ip_address VARCHAR(45) UNIQUE NOT NULL,
    mac_address VARCHAR(17),
    model VARCHAR(255),
    vendor VARCHAR(255),
    location VARCHAR(255),
    status ENUM('online','offline','warning','critical','unknown'),
    is_monitored BOOLEAN DEFAULT TRUE,
    snmp_enabled BOOLEAN DEFAULT TRUE,
    snmp_version VARCHAR(10) DEFAULT '2c',
    snmp_community VARCHAR(100),
    last_seen TIMESTAMP,
    uptime_seconds INTEGER DEFAULT 0,
    building_id INTEGER REFERENCES buildings(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);
```

### Device Metrics Table (TimescaleDB Hypertable)
```sql
CREATE TABLE device_metrics (
    id SERIAL PRIMARY KEY,
    device_id INTEGER REFERENCES devices(id),
    timestamp TIMESTAMP DEFAULT NOW(),
    cpu_usage FLOAT,
    memory_usage FLOAT,
    memory_total INTEGER,
    memory_used INTEGER,
    traffic_in INTEGER,
    traffic_out INTEGER,
    bandwidth_in FLOAT,
    bandwidth_out FLOAT,
    ping_latency FLOAT,
    packet_loss FLOAT,
    error_rate FLOAT
);

-- Convert to hypertable
SELECT create_hypertable('device_metrics', 'timestamp');
```

### Alerts Table
```sql
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    device_id INTEGER REFERENCES devices(id),
    severity ENUM('info','warning','critical'),
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    is_resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP,
    resolved_by VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);
```

## 🔌 API Endpoints

### Buildings
- `GET /api/buildings` - List all buildings
- `GET /api/buildings/{id}` - Get building details
- `POST /api/buildings` - Create building
- `PUT /api/buildings/{id}` - Update building
- `DELETE /api/buildings/{id}` - Delete building

### Devices
- `GET /api/devices` - List devices (with filters)
- `GET /api/devices/map` - Get devices for map
- `GET /api/devices/{id}` - Get device details
- `POST /api/devices` - Create device
- `PUT /api/devices/{id}` - Update device
- `DELETE /api/devices/{id}` - Delete device

### Metrics
- `GET /api/metrics/device/{id}` - Get device metrics (time range)
- `GET /api/metrics/device/{id}/latest` - Get latest metric

### Alerts
- `GET /api/alerts` - List alerts (with filters)
- `GET /api/alerts/{id}` - Get alert details
- `PUT /api/alerts/{id}/resolve` - Resolve alert
- `DELETE /api/alerts/{id}` - Delete alert

### WebSocket
- `WS /ws` - Real-time updates

## 🚀 Deployment Architecture

### Development
```
Docker Compose
├── PostgreSQL:5432
├── Redis:6379
├── Backend:8000
├── Frontend:3000
└── Nginx:80
```

### Production Recommendations
```
Load Balancer (Nginx/HAProxy)
    ↓
├── Frontend Servers (Static hosting / CDN)
├── Backend Servers (Multiple instances)
├── PostgreSQL (Master-Replica)
├── Redis (Cluster mode)
└── Monitoring (Prometheus + Grafana)
```

## 🔒 Security Considerations

1. **Authentication**: Add JWT-based auth
2. **HTTPS**: Enable TLS in production
3. **Rate Limiting**: Implement API rate limits
4. **SNMP Security**: Use SNMPv3 with encryption
5. **Database**: Strong passwords, network isolation
6. **CORS**: Restrict to specific origins
7. **Input Validation**: All inputs validated with Pydantic

## 📊 Monitoring & Observability

### Application Monitoring
- Health check endpoint: `/health`
- Metrics endpoint (Prometheus format)
- Structured logging with correlation IDs

### Infrastructure Monitoring
- Database performance (query times)
- Redis cache hit rates
- WebSocket connection counts
- API response times

## 🔧 Configuration

### Environment Variables
See `.env.example` for all available options:
- Database connection strings
- SNMP configuration
- Monitoring intervals
- Alert thresholds
- Optional integrations (Zabbix, email)

## 📈 Scalability

### Horizontal Scaling
- Multiple backend instances behind load balancer
- Redis for shared session state
- Database read replicas for queries

### Vertical Scaling
- Increase monitoring interval for more devices
- Optimize database queries with indexes
- Use connection pooling

### Performance Tips
- TimescaleDB for efficient time-series storage
- Redis caching for frequently accessed data
- WebSocket for real-time updates (no polling)
- Batch SNMP queries where possible

## 🎯 Future Enhancements

1. **Authentication & Authorization**: User roles and permissions
2. **Notification System**: Email/SMS/Slack alerts
3. **Advanced Analytics**: ML-based anomaly detection
4. **Network Topology**: Visualize device connections
5. **Configuration Management**: Backup device configs
6. **Reporting**: PDF reports, scheduled exports
7. **Mobile App**: React Native companion app
8. **Multi-Campus**: Support for multiple campuses
