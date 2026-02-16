# Akdeniz Üniversitesi Kampüs Network İzleme Sistemi

## 📊 Proje Hakkında

Bu proje, Akdeniz Üniversitesi kampüsündeki network cihazlarının (switch, router, access point) gerçek zamanlı izlenmesi ve görselleştirmesi için geliştirilmiş modern bir web uygulamasıdır.

## 🎯 Özellikler

- **İnteraktif Kampüs Haritası**: Leaflet.js ile 2D kampüs haritası
- **Gerçek Zamanlı İzleme**: WebSocket ile anlık cihaz durumu güncellemeleri
- **SNMP Entegrasyonu**: Network cihazlarından otomatik veri toplama
- **Akıllı Alarm Sistemi**: Arıza durumlarında otomatik bildirim
- **Detaylı Dashboard**: Cihaz metrikleri, trafik analizleri ve geçmiş
- **Multi-Tenant**: Birden fazla bina ve lokasyon desteği

## 🛠️ Teknoloji Stack

### Frontend
- React 18 + TypeScript
- Leaflet.js (Harita)
- Socket.IO Client (Real-time)
- Tailwind CSS + shadcn/ui
- Recharts (Grafikler)

### Backend
- FastAPI (Python 3.11+)
- PostgreSQL + TimescaleDB
- Redis (Caching)
- SQLAlchemy ORM
- pysnmp (SNMP protokolü)

### DevOps
- Docker & Docker Compose
- Nginx (Reverse Proxy)

## 🚀 Hızlı Başlangıç

### Gereksinimler
- Docker & Docker Compose
- Node.js 18+ (local development için)
- Python 3.11+ (local development için)

### Installation

1. **Repository'yi klonlayın**
```bash
git clone <repo-url>
cd NetStatus2
```

2. **Environment değişkenlerini ayarlayın**
```bash
cp .env.example .env
# .env dosyasını düzenleyin
```

3. **Docker ile başlatın**
```bash
docker-compose up -d
```

4. **Uygulamaya erişin**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📁 Proje Yapısı

```
NetStatus2/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Konfigürasyon
│   │   ├── models/         # Database modelleri
│   │   ├── services/       # Business logic
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── components/    # React bileşenleri
│   │   ├── pages/         # Sayfalar
│   │   ├── hooks/         # Custom hooks
│   │   └── services/      # API servisleri
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🔧 Geliştirme

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm run dev
```

## 📊 Database Schema

### Buildings (Binalar)
- ID, Name, Location (lat/lng), Description, Total Devices

### Devices (Cihazlar)
- ID, Name, Type, IP Address, Building ID, Status, Last Seen

### Device Metrics (Metrikler)
- Timestamp, Device ID, CPU Usage, Memory Usage, Traffic In/Out

### Alerts (Alarmlar)
- ID, Device ID, Severity, Message, Timestamp, Resolved

## 🔐 Güvenlik

- JWT Authentication
- Role-based Access Control (RBAC)
- API Rate Limiting
- HTTPS/TLS encryption (Production)

## 📝 API Dökümantasyonu

API dökümantasyonuna http://localhost:8000/docs adresinden erişebilirsiniz.

## 🤝 Katkıda Bulunma

Pull request'ler memnuniyetle karşılanır. Büyük değişiklikler için lütfen önce bir issue açın.

## 📄 Lisans

MIT License

## 👥 İletişim

Akdeniz Üniversitesi - Bilgi İşlem Daire Başkanlığı
