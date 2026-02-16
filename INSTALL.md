# Akdeniz Üniversitesi Network Monitoring - Kurulum Kılavuzu

## 🚀 Hızlı Başlangıç

### 1. Projeyi İndirin
```powershell
cd C:\Users\yunuscan\Desktop\NetStatus2
```

### 2. Environment Değişkenlerini Ayarlayın
```powershell
Copy-Item .env.example .env
# .env dosyasını düzenleyin ve gerekli değişiklikleri yapın
```

### 3. Docker ile Başlatın
```powershell
docker-compose up -d
```

Bu komut şunları başlatacak:
- PostgreSQL veritabanı (TimescaleDB ile)
- Redis cache
- FastAPI backend
- React frontend
- Nginx reverse proxy

### 4. Veritabanını Seed Edin (Örnek Veri)
```powershell
# Backend container'a bağlanın
docker exec -it netstatus_backend bash

# Seed script'i çalıştırın
python scripts/seed_data.py
```

### 5. Uygulamaya Erişin
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs (Swagger):** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

## 📊 Örnek Veriler

Seed script ile eklenen veriler:
- 5 Bina (Mühendislik, Fen, İİBF, Kütüphane, Rektörlük)
- Her binada 6 cihaz (Switch'ler, Access Point'ler, Router)
- Toplam ~30 network cihazı
- Farklı durumlar (online, offline, warning)

## 🔧 Manuel Kurulum (Docker kullanmadan)

### Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# PostgreSQL ve Redis'in çalıştığından emin olun
# .env dosyasındaki bağlantı bilgilerini güncelleyin

# Veritabanını başlatın
python -c "from app.core.database import engine, Base; Base.metadata.create_all(engine)"

# Seed data
python scripts/seed_data.py

# Uygulamayı başlatın
uvicorn app.main:app --reload
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

## 🎯 Kullanım

### Dashboard
- Kampüs haritası üzerinde binalar ve cihaz durumları
- Gerçek zamanlı durum güncellemeleri
- İstatistikler (toplam cihaz, online/offline sayıları)
- Son alarmlar paneli

### Devices
- Tüm cihazların listesi
- Filtreleme (bina, tip, durum)
- Detaylı cihaz bilgileri

### Alerts
- Aktif alarmlar
- Kritik/Warning filtreleme
- Gerçek zamanlı alarm güncellemeleri

## 🔐 Güvenlik Notları

**ÜRETİM ORTAMI İÇİN MUTLAKA DEĞİŞTİRİN:**
- `.env` dosyasındaki `SECRET_KEY`
- Veritabanı şifreleri
- SNMP community string'leri
- CORS ayarları (Frontend URL'leri belirtin)

## 📝 API Kullanımı

### Buildings
```
GET    /api/buildings          # Tüm binaları listele
GET    /api/buildings/{id}     # Bina detayı
POST   /api/buildings          # Yeni bina ekle
PUT    /api/buildings/{id}     # Bina güncelle
DELETE /api/buildings/{id}     # Bina sil
```

### Devices
```
GET    /api/devices            # Tüm cihazları listele
GET    /api/devices/map        # Harita için cihazlar
GET    /api/devices/{id}       # Cihaz detayı
POST   /api/devices            # Yeni cihaz ekle
PUT    /api/devices/{id}       # Cihaz güncelle
DELETE /api/devices/{id}       # Cihaz sil
```

### Metrics
```
GET    /api/metrics/device/{id}        # Cihaz metrikleri
GET    /api/metrics/device/{id}/latest # Son metrik
```

### Alerts
```
GET    /api/alerts                 # Alarmları listele
PUT    /api/alerts/{id}/resolve    # Alarm çöz
```

## 🔄 WebSocket Bağlantısı

Frontend otomatik olarak WebSocket bağlantısı kurar:
```typescript
ws://localhost:8000/ws
```

Mesaj tipleri:
- `device_update`: Cihaz durumu değişti
- `alert`: Yeni alarm
- `building_update`: Bina istatistikleri güncellendi

## 🐛 Troubleshooting

### Backend başlamıyor
- PostgreSQL ve Redis container'larının çalıştığını kontrol edin
- `.env` dosyasındaki bağlantı bilgilerini kontrol edin
- Log'ları kontrol edin: `docker logs netstatus_backend`

### Frontend harita göstermiyor
- Browser console'da hata var mı kontrol edin
- Backend API'ye erişilebildiğini kontrol edin
- Leaflet CSS'inin yüklendiğini kontrol edin

### SNMP çalışmıyor
- Cihazlarda SNMP'nin aktif olduğunu kontrol edin
- Community string'in doğru olduğunu kontrol edin
- Firewall kurallarını kontrol edin (UDP 161)

### WebSocket bağlanamıyor
- Backend'in WebSocket endpoint'inin çalıştığını kontrol edin
- CORS ayarlarını kontrol edin
- Nginx proxy ayarlarını kontrol edin

## 📞 Destek

Sorularınız için:
- GitHub Issues açın
- Dokümantasyonu inceleyin: http://localhost:8000/docs
- Log dosyalarını kontrol edin

## 🎓 Geliştirme

Yeni özellikler eklemek için:
1. Backend: `app/api/` altına yeni endpoint'ler
2. Frontend: `src/pages/` veya `src/components/` altına yeni bileşenler
3. Database: `app/models/models.py`'de model değişiklikleri

Hot reload aktif olduğu için değişiklikler otomatik yansıyacaktır.
