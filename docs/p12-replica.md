# P12 — Read replica va read-your-writes

PostgreSQL asosiy bazasi 5432-portda, o‘qish replikasi 5433-portda. Redis 6379-portda. Yangi lab muhitida quyidagi buyruqlarni loyiha papkasida bajaring.

```powershell
docker compose up -d db replica cache
python -m pip install -r requirements.txt
$env:DATABASE_URL = 'postgresql://hotel:hotel-local@127.0.0.1:5432/hotel'
$env:REPLICA_DATABASE_URL = 'postgresql://hotel:hotel-local@127.0.0.1:5433/hotel'
$env:REDIS_URL = 'redis://127.0.0.1:6379'
python server.py
```

API 8080-portda ishlaydi. Bir bronni yaratib, javobdagi ID bilan ikkita o‘qishni solishtiring. Birinchi so‘rov cookie yubormaydi. Ikkinchi so‘rovda POST bergan cookie ishlatiladi.

```powershell
curl.exe -i -c hotel.cookies -H 'Content-Type: application/json' --data-binary '@docs/requests/booking.json' http://localhost:8080/reservations
curl.exe -i http://localhost:8080/reservations/BRON_ID
curl.exe -i -b hotel.cookies http://localhost:8080/reservations/BRON_ID
```

Tajriba yaqqol ko‘rinishi uchun replikada `SELECT pg_wal_replay_pause();` bajariladi. POST javobidan so‘ng cookie bilan yuborilgan GET besh soniya ichida asosiy bazadan 200 oladi. Cookie’siz GET replikadan 404 olishi mumkin. Yangi terminal ochib ID yozishga ketadigan vaqt oynadan oshsa, bu ikki so‘rovni oldindan tayyorlangan skript yordamida yuboring. Tajribadan so‘ng replikada `SELECT pg_wal_replay_resume();` bajaring.

- [Lag o‘lchovlari va nosozlik tajribasi](replica-lag.md)
- [ADR-006 — O‘qish yo‘nalishi](adr-006-read-replica.md)
- [Yo‘nalish va nosozlik chizmalari](p12-architecture.drawio)
- [Kurs taqdimoti](https://teaching.ultimerinc.com/#/P12/welcome)
