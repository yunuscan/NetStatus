# 🚀 Hızlı Başlangıç Kılavuzu

## Projeyi Çalıştırma (3 Adım)

### 1️⃣ Environment Ayarları
```powershell
# .env dosyasını oluştur
Copy-Item .env.example .env

# Frontend .env
Copy-Item frontend\.env.example frontend\.env
```

### 2️⃣ Docker ile Başlat
```powershell
# Tüm servisleri başlat
docker-compose up -d

# Log'ları izle
docker-compose logs -f
```

### 3️⃣ Örnek Veri Yükle
```powershell
# Backend container'a bağlan
docker exec -it netstatus_backend bash

# Seed script'i çalıştır
python scripts/seed_data.py

# Container'dan çık
exit
```

## Erişim

| Servis | URL | Açıklama |
|--------|-----|----------|
| **Frontend** | http://localhost:3000 | Ana uygulama |
| **Backend API** | http://localhost:8000 | REST API |
| **API Docs** | http://localhost:8000/docs | Swagger UI |
| **Health Check** | http://localhost:8000/health | Sistem durumu |

## Servisler

- **PostgreSQL**: `localhost:5432`
- **Redis**: `localhost:6379`
- **Backend**: `localhost:8000`
- **Frontend**: `localhost:3000`
- **Nginx**: `localhost:80`

## Özellikler

✅ İnteraktif kampüs haritası (Leaflet.js)
✅ Gerçek zamanlı cihaz durumu (WebSocket)
✅ SNMP entegrasyonu
✅ Ping monitoring
✅ Otomatik alarm sistemi
✅ Metrik toplama (CPU, Memory, Traffic)
✅ Zaman serisi verileri (TimescaleDB)
✅ Modern ve responsive UI

## Durdurma

```powershell
docker-compose down
```

## Troubleshooting

### Port zaten kullanımda
```powershell
# Port kullanımını kontrol et
netstat -ano | findstr :8000
netstat -ano | findstr :3000

# Kullanılıyorsa docker-compose.yml'de portları değiştir
```

### Container başlamıyor
```powershell
# Log'ları kontrol et
docker-compose logs backend
docker-compose logs postgres

# Container'ları yeniden başlat
docker-compose restart
```

## Detaylı Dokümantasyon

- [README.md](README.md) - Genel bakış
- [INSTALL.md](INSTALL.md) - Kurulum detayları
- [ARCHITECTURE.md](ARCHITECTURE.md) - Sistem mimarisi

## İlk Kullanım

1. http://localhost:3000 adresine git
2. Dashboard'da kampüs haritasını gör
3. Binalar üzerine tıkla
4. Cihaz durumlarını incele
5. Alerts sayfasından alarmları kontrol et

## Test Verileri

Seed script ile eklenen:
- 5 Bina (Mühendislik, Fen, İİBF, Kütüphane, Rektörlük)
- ~30 Network cihazı
  - Switch'ler
  - Access Point'ler
  - Router'lar
- Farklı durumlar (online, offline, warning)

## Screenshots

Dashboard görünümü:
- Sol panel: İstatistikler
- Merkez: İnteraktif harita
- Sağ panel: Güncel alarmlar

## Güvenlik Notları

⚠️ **ÜRETİM İÇİN MUTLAKA DEĞİŞTİR:**
- `.env` dosyasındaki `SECRET_KEY`
- Database şifreleri
- SNMP community string'leri

## Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun
3. Commit yapın
4. Push edin
5. Pull Request açın

## 📧 İletişim

Akdeniz Üniversitesi - Bilgi İşlem Daire Başkanlığı
