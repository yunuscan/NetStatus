# API Kullanım Örnekleri

Bu dokümanda Akdeniz Üniversitesi Network Monitoring API'nin kullanım örnekleri bulunmaktadır.

## 🔗 Base URL

```
Development: http://localhost:8000
Production: https://netmon.akdeniz.edu.tr
```

## 📊 Buildings API

### Tüm binaları listele
```bash
curl -X GET "http://localhost:8000/api/buildings"
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Mühendislik Fakültesi",
    "code": "MUH-A",
    "latitude": 36.8969,
    "longitude": 30.7133,
    "description": "Ana mühendislik binası",
    "floor_count": 5,
    "device_count": 6,
    "online_devices": 5,
    "offline_devices": 1,
    "created_at": "2026-02-16T10:00:00Z"
  }
]
```

### Yeni bina ekle
```bash
curl -X POST "http://localhost:8000/api/buildings" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Tıp Fakültesi",
    "code": "TIP-F",
    "latitude": 36.8985,
    "longitude": 30.7145,
    "description": "Tıp fakültesi binası",
    "floor_count": 8
  }'
```

### Bina güncelle
```bash
curl -X PUT "http://localhost:8000/api/buildings/1" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Güncellenmiş açıklama",
    "floor_count": 6
  }'
```

### Bina sil
```bash
curl -X DELETE "http://localhost:8000/api/buildings/1"
```

## 💻 Devices API

### Tüm cihazları listele
```bash
curl -X GET "http://localhost:8000/api/devices"
```

### Filtreleme ile cihaz listele
```bash
# Binaya göre
curl -X GET "http://localhost:8000/api/devices?building_id=1"

# Tipe göre
curl -X GET "http://localhost:8000/api/devices?device_type=switch"

# Duruma göre
curl -X GET "http://localhost:8000/api/devices?status=offline"

# Kombine filtre
curl -X GET "http://localhost:8000/api/devices?building_id=1&status=online"
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "MUH-A-SW-Core",
    "device_type": "switch",
    "ip_address": "10.0.1.1",
    "mac_address": "00:1A:2B:3C:4D:5E",
    "model": "Cisco Catalyst 9300",
    "vendor": "Cisco",
    "location": "Server Room",
    "status": "online",
    "building_id": 1,
    "is_monitored": true,
    "snmp_enabled": true,
    "last_seen": "2026-02-16T14:30:00Z",
    "uptime_seconds": 86400,
    "created_at": "2026-02-16T10:00:00Z"
  }
]
```

### Harita için cihazları getir
```bash
curl -X GET "http://localhost:8000/api/devices/map"
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "MUH-A-SW-Core",
    "device_type": "switch",
    "status": "online",
    "ip_address": "10.0.1.1",
    "building_id": 1,
    "building_name": "Mühendisik Fakültesi",
    "latitude": 36.8969,
    "longitude": 30.7133
  }
]
```

### Yeni cihaz ekle
```bash
curl -X POST "http://localhost:8000/api/devices" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "MUH-A-SW-Floor3",
    "device_type": "switch",
    "ip_address": "10.0.1.30",
    "model": "Cisco Catalyst 2960",
    "vendor": "Cisco",
    "location": "3rd Floor",
    "building_id": 1,
    "is_monitored": true,
    "snmp_enabled": true,
    "snmp_community": "public"
  }'
```

### Cihaz güncelle
```bash
curl -X PUT "http://localhost:8000/api/devices/1" \
  -H "Content-Type: application/json" \
  -d '{
    "location": "1st Floor Server Room",
    "is_monitored": true
  }'
```

### Cihaz sil
```bash
curl -X DELETE "http://localhost:8000/api/devices/1"
```

## 📈 Metrics API

### Cihaz metriklerini getir
```bash
# Son 24 saat
curl -X GET "http://localhost:8000/api/metrics/device/1"

# Son 48 saat
curl -X GET "http://localhost:8000/api/metrics/device/1?hours=48"

# Limit belirt
curl -X GET "http://localhost:8000/api/metrics/device/1?hours=24&limit=100"
```

**Response:**
```json
[
  {
    "id": 1,
    "device_id": 1,
    "timestamp": "2026-02-16T14:30:00Z",
    "cpu_usage": 45.2,
    "memory_usage": 62.8,
    "traffic_in": 123456789,
    "traffic_out": 987654321,
    "bandwidth_in": 85.5,
    "bandwidth_out": 92.3,
    "ping_latency": 1.5,
    "packet_loss": 0.0
  }
]
```

### Son metrik
```bash
curl -X GET "http://localhost:8000/api/metrics/device/1/latest"
```

## 🚨 Alerts API

### Alarmları listele
```bash
curl -X GET "http://localhost:8000/api/alerts"
```

### Filtreleme ile alarm listele
```bash
# Çözülmemiş alarmlar
curl -X GET "http://localhost:8000/api/alerts?is_resolved=false"

# Kritik alarmlar
curl -X GET "http://localhost:8000/api/alerts?severity=critical"

# Cihaza özel alarmlar
curl -X GET "http://localhost:8000/api/alerts?device_id=1"

# Kombine
curl -X GET "http://localhost:8000/api/alerts?severity=critical&is_resolved=false"
```

**Response:**
```json
[
  {
    "id": 1,
    "device_id": 1,
    "severity": "critical",
    "title": "Device Offline",
    "message": "Device MUH-A-SW-Core is not responding to ping",
    "is_resolved": false,
    "resolved_at": null,
    "resolved_by": null,
    "created_at": "2026-02-16T14:25:00Z"
  }
]
```

### Alarm çöz
```bash
curl -X PUT "http://localhost:8000/api/alerts/1/resolve" \
  -H "Content-Type: application/json" \
  -d '{
    "resolved_by": "admin@akdeniz.edu.tr"
  }'
```

### Alarm sil
```bash
curl -X DELETE "http://localhost:8000/api/alerts/1"
```

## 🔌 WebSocket API

### WebSocket Bağlantısı
```javascript
const socket = io('ws://localhost:8000/ws', {
  transports: ['websocket']
});

socket.on('connect', () => {
  console.log('Connected to WebSocket');
});

socket.on('message', (data) => {
  console.log('Received:', data);
  
  switch(data.type) {
    case 'device_update':
      console.log(`Device ${data.device_id} is now ${data.status}`);
      break;
    case 'alert':
      console.log('New alert:', data.data);
      break;
    case 'building_update':
      console.log('Building stats updated:', data.stats);
      break;
  }
});

socket.on('disconnect', () => {
  console.log('Disconnected from WebSocket');
});
```

**Mesaj Formatları:**

Device Update:
```json
{
  "type": "device_update",
  "device_id": 1,
  "status": "online",
  "timestamp": "2026-02-16T14:30:00Z",
  "data": {
    "metrics": {
      "cpu_usage": 45.2,
      "memory_usage": 62.8,
      "ping_latency": 1.5
    }
  }
}
```

Alert:
```json
{
  "type": "alert",
  "data": {
    "id": 1,
    "device_id": 1,
    "severity": "critical",
    "title": "Device Offline",
    "message": "Device is not responding",
    "created_at": "2026-02-16T14:25:00Z"
  }
}
```

## 🔍 Health Check

```bash
curl -X GET "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "monitoring_active": true
}
```

## 📝 Python Örnekleri

### Requests ile kullanım
```python
import requests

BASE_URL = "http://localhost:8000"

# Tüm cihazları getir
response = requests.get(f"{BASE_URL}/api/devices")
devices = response.json()

for device in devices:
    print(f"{device['name']}: {device['status']}")

# Yeni cihaz ekle
new_device = {
    "name": "Test-Switch",
    "device_type": "switch",
    "ip_address": "10.0.99.1",
    "building_id": 1,
    "is_monitored": True
}

response = requests.post(
    f"{BASE_URL}/api/devices",
    json=new_device
)

print(f"Created device with ID: {response.json()['id']}")
```

### WebSocket ile kullanım
```python
import socketio

sio = socketio.Client()

@sio.on('connect')
def on_connect():
    print('Connected to WebSocket')

@sio.on('message')
def on_message(data):
    if data['type'] == 'device_update':
        print(f"Device {data['device_id']}: {data['status']}")
    elif data['type'] == 'alert':
        print(f"Alert: {data['data']['title']}")

@sio.on('disconnect')
def on_disconnect():
    print('Disconnected from WebSocket')

sio.connect('http://localhost:8000', transports=['websocket'])
sio.wait()
```

## 🔐 Authentication (Gelecek özellik)

```bash
# Login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "password"
  }'

# Response
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}

# Authenticated request
curl -X GET "http://localhost:8000/api/devices" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..."
```

## 📊 Pagination

Büyük veri setleri için pagination:

```bash
# İlk sayfa (default: skip=0, limit=100)
curl -X GET "http://localhost:8000/api/devices?skip=0&limit=50"

# İkinci sayfa
curl -X GET "http://localhost:8000/api/devices?skip=50&limit=50"

# Üçüncü sayfa
curl -X GET "http://localhost:8000/api/devices?skip=100&limit=50"
```

## ⚠️ Error Responses

### 404 Not Found
```json
{
  "detail": "Device not found"
}
```

### 400 Bad Request
```json
{
  "detail": "Device with this IP address already exists"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "ip_address"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## 📚 Daha Fazla Bilgi

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI Spec: http://localhost:8000/openapi.json

## 💡 Tips

1. **Rate Limiting**: API'ye aşırı istek göndermemeye dikkat edin
2. **Caching**: Sık değişmeyen veriler için Redis cache kullanılıyor
3. **WebSocket**: Real-time güncellemeler için WebSocket kullanın, polling yerine
4. **Filtering**: Büyük veri setleri için her zaman filtre kullanın
5. **Pagination**: Büyük listeler için pagination kullanın

## 🔧 Debug

API response'larını görmek için verbose mode:

```bash
curl -v -X GET "http://localhost:8000/api/devices"
```

JSON output'u formatlamak için `jq`:

```bash
curl -X GET "http://localhost:8000/api/devices" | jq '.'
```
