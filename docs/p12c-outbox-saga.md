# P12c — Outbox, saga va versiya to‘qnashuvi

## 1. Outbox va takroriy xabar

Oddiy rejimda bron saqlangach va tasdiq yuborilishidan oldin jarayon to‘xtasa, bron yozuvi qoladi, yetkazish uchun bardavom yozuv qolmaydi. `HOTEL_OUTBOX=1` bo‘lsa, bron va uning outbox yozuvi aynan bitta PostgreSQL tranzaksiyasiga kiradi. Relay RabbitMQ xabarni qabul qilganini tasdiqlagachgina `sent_at` yoziladi.

```powershell
docker compose up -d db payments broker
python -m pip install -r requirements.txt
$env:DATABASE_URL = 'postgresql://hotel:hotel-local@127.0.0.1:5432/hotel'
$env:PAYMENTS_DATABASE_URL = 'postgresql://hotel:hotel-local@127.0.0.1:5434/payments'
$env:AMQP_URL = 'amqp://hotel:broker-local@127.0.0.1:5672/%2F'
$env:HOTEL_OUTBOX = '1'
python server.py
```

Avvalgi Docker jildi bilan ishlaganda `db/012c-workflows.sql` faylini asosiy bazaga qo‘llang. Ikkinchi terminalda URL o‘zgaruvchilarini qayta belgilang. HTTP orqali yangi bron yarating, keyin quyidagilarni bajaring.

```powershell
python -m labs.p12c_outbox relay --crash-after-publish
python -m labs.p12c_outbox relay
python -m labs.p12c_outbox receiver
```

Bir xil ID ikki marta keladi. PostgreSQL’dagi delivery jadvalining primary key’i faqat bitta simulyatsiya qilingan email yozuvi saqlanishini ta’minlaydi. RabbitMQ uchun durable queue, publisher confirm va commitdan keyingi consumer ACK ishlatilgan. Haqiqiy SMTP integratsiyasi bu labga kirmaydi.

## 2. Saga va operator navbati

```powershell
python -m labs.p12c_saga start --id demo-refund --request docs/requests/saga-refund.json
python -m labs.p12c_saga in-tray
python -m labs.p12c_saga retry-refund --id demo-refund
```

Tekshirilgan og‘ir holat `RESERVED → CHARGED → REFUND → NEEDS_REVIEW`. Refund xatosida ish operator navbatida qoladi. Operator qayta uringach pul qaytariladi va bron bekor qilinadi. Muvaffaqiyatli holat, to‘lov rad etilgan holat va avtomatik refund ham tekshirildi. Bir xil saga ID bilan ishni qayta boshlash yangi bron yoki yangi to‘lov yaratmaydi.

## 3. Ikki mustaqil tahrir

```powershell
python -m labs.p12c_versions BRON_ID
```

Resepshn hisoblagichi `{"front-desk":1}`, telefon hisoblagichi `{"mobile":1}`. Har ikki tahrir bitta komponentda oldinda. Natija `conflict`, ikki matn ham saqlanadi. Bu tajriba izohlardagi ziddiyatni ko‘rsatadi. Bir xona ikki marta band qilinishidan asosiy baza cheklovi himoya qiladi.

## ADR-008 — Outbox, saga va bitta bazadagi qoida

Bron va xabar yozuvini bitta PostgreSQL tranzaksiyasida saqlaymiz. To‘lov va qaytarish alohida tizimga tegishli bo‘lgani uchun saga va qayta bajarishga yaroqli amallardan foydalanamiz. Xonaning bir vaqtning o‘zida ikkita bronga berilmasligi bitta asosiy bazada tekshiriladi. Tahrirlar mustaqil bo‘lsa, vaqt belgisiga qarab birini o‘chirish o‘rniga operatorga ikkisi ko‘rsatiladi.

Native PostgreSQL 17.12 sinovida yo‘qolgan tasdiq, publishdan keyingi uzilish, ikki yetkazishdan bitta natija, saga holatlari va ikkala tahrir tekshirildi. Broker uzilishi ayni paytda sinov adapterida takrorlandi. RabbitMQ konteynerida to‘liq ishga tushirish bu kompyuterda tekshirilmagan.

[Outbox, saga va versiya chizmalari](p12-architecture.drawio) · [Kurs materiali](https://teaching.ultimerinc.com/#/topics/P12c)
