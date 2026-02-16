# 🚀 Başlangıç Komutları

## Projeyi İlk Kez Çalıştırma

```powershell
# 1. Workspace'e git
cd C:\Users\yunuscan\Desktop\NetStatus2

# 2. Environment dosyalarını oluştur
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env

# 3. Docker servisleri başlat
docker-compose up -d

# 4. Backend log'larını izle (opsiyonel)
docker-compose logs -f backend

# 5. Veritabanı hazır olana kadar bekle (20-30 saniye)
Start-Sleep -Seconds 30

# 6. Örnek verileri yükle
docker exec -it netstatus_backend python scripts/seed_data.py

# 7. Tarayıcıda aç
Start-Process "http://localhost:3000"
Start-Process "http://localhost:8000/docs"
```

## Günlük Kullanım

```powershell
# Başlat
docker-compose up -d

# Durdur
docker-compose down

# Restart
docker-compose restart

# Log'ları gör
docker-compose logs -f

# Sadece backend log
docker-compose logs -f backend

# Container durumlarını kontrol et
docker-compose ps
```

## Temizlik

```powershell
# Servisleri durdur ve verileri sil
docker-compose down -v

# Her şeyi sıfırla ve yeniden başlat
docker-compose down -v
docker-compose up -d
docker exec -it netstatus_backend python scripts/seed_data.py
```

## Hata Ayıklama

```powershell
# Backend container'a bağlan
docker exec -it netstatus_backend bash

# PostgreSQL'e bağlan
docker exec -it netstatus_postgres psql -U netstatus -d netstatus_db

# Redis'e bağlan
docker exec -it netstatus_redis redis-cli

# Log dosyalarını kontrol et
docker-compose logs backend | Select-String "error"
docker-compose logs frontend | Select-String "error"
```

## Port Kullanımı

- **3000**: React Frontend
- **8000**: FastAPI Backend
- **5432**: PostgreSQL
- **6379**: Redis
- **80**: Nginx (opsiyonel)

## Başarı Kontrolü

### ✅ Backend Hazır mı?
```powershell
Invoke-WebRequest http://localhost:8000/health
```

Response: `{"status":"healthy","monitoring_active":true}`

### ✅ Frontend Hazır mı?
```powershell
Start-Process "http://localhost:3000"
```

Harita görünüyorsa hazır!

### ✅ Veri var mı?
```powershell
Invoke-WebRequest http://localhost:8000/api/buildings | ConvertFrom-Json
```

5 bina dönüyorsa veri yüklenmiş!

## İlk Kullanım Checklist

- [ ] Docker Desktop çalışıyor
- [ ] Port'lar boş (3000, 8000, 5432, 6379)
- [ ] `.env` dosyası oluşturuldu
- [ ] `docker-compose up -d` çalıştırıldı
- [ ] Seed data yüklendi
- [ ] http://localhost:3000 açıldı
- [ ] Haritada binalar görünüyor
- [ ] Cihaz durumları gösteriliyor

## Sorun Giderme

### Port zaten kullanımda
```powershell
# Port kullanan process'i bul
netstat -ano | findstr :8000

# Process'i kapat (PID ile)
Stop-Process -Id <PID> -Force
```

### Docker servisi başlamıyor
```powershell
# Container'ı yeniden oluştur
docker-compose up -d --force-recreate backend

# Log'ları kontrol et
docker-compose logs backend
```

### Frontend harita göstermiyor
1. Browser console'da hata var mı kontrol et (F12)
2. Backend API'ye erişim var mı test et: http://localhost:8000/docs
3. `.env` dosyasını kontrol et
4. Frontend container'ı restart et: `docker-compose restart frontend`

## Başarılı Kurulum Göstergeleri

✅ **Terminal'de görmelisiniz:**
```
netstatus_postgres    ... Up
netstatus_redis       ... Up  
netstatus_backend     ... Up
netstatus_frontend    ... Up
netstatus_nginx       ... Up
```

✅ **Tarayıcıda görmelisiniz:**
- İnteraktif Akdeniz Üniversitesi haritası
- 5 bina marker'ı
- Üst kısımda istatistikler
- Sağ tarafta alarm paneli
- Sol üstte "Connected" durumu

✅ **API Docs'ta görmelisiniz:**
- http://localhost:8000/docs
- 4 ana kategori (Buildings, Devices, Alerts, Metrics)
- Her endpoint için "Try it out" butonu

## Tebrikler! 🎉

Artık Akdeniz Üniversitesi Network İzleme Sistemi çalışıyor!

### Sırada ne var?

1. **Gerçek Cihazları Ekle**: API üzerinden veya frontend'den
2. **SNMP Ayarla**: Gerçek cihazlarınızın IP ve community string'lerini girin
3. **Alarmları İzle**: Cihaz offline oldukça otomatik alarm oluşur
4. **Metrikleri İncele**: Grafana entegrasyonu ekleyin (opsiyonel)

### Destek

Sorun mu yaşıyorsunuz? 
- [INSTALL.md](INSTALL.md) - Detaylı kurulum
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Sorun giderme
- GitHub Issues - Sorunları bildirin
