# Hotel Booking loyihasini tushuntirish

Mehmon belgilangan kunlar uchun bo‘sh xonani topadi, bron yaratadi, uning holatini ko‘radi yoki bekor qiladi. Bron qilingan tunlar bir xona uchun ustma-ust tushmasligi kerak. Shu bitta qoida loyiha katta bo‘lganda ham saqlanadi.

| Amaliyot | Vazifa va tekshiruv |
| --- | --- |
| P01 | Konsert misolidan foydalanib bron talablarini yozish. Talab va kutilgan natija bor. Sherik fikri uchun alohida javob olinmagan. |
| P02 | Ota va bola jarayonlarini kuzatish. Bola kirishni kutdi, faylga yozdi va 0 kodi bilan chiqdi. |
| P03 | Xona, mehmon va bronni modellashtirish. Izlash, bronlash, bekor qilish, ko‘rish va ustma-ust sanalarni tekshirish. |
| P04 | Saqlash va xabar yuborishni interfeyslar orqali almashtirish. Testlar avvalgi natijalarni tekshiradi. |
| P05–P06 | Rooms, Reservations, Payments va Notifications chegaralarini chizish, so‘ng ularni modullarga ajratish. |
| P07 | REST API va PostgreSQL. Asosiy uch amal POST, GET va DELETE orqali bajariladi. |
| P08 | Redis orqali bo‘sh xonalar qidiruvini keshlash. Eskirgan kesh testi bor. Haqiqiy Redis median va p95 o‘lchovi qolgan. |
| P09 | Ikki parallel bronni solishtirish. Himoyasiz holatda ikkita yozuv, to‘rtta himoya variantining har birida bitta yozuv saqlandi. |
| P10 | Sekin xabar yuborishni cheklangan fon navbatiga o‘tkazish. Test navbat to‘lishi va qabul qilingan xabarlarning yakunlanishini ko‘rsatadi. |
| P11 | Bir xil idempotency kaliti takrorlangan so‘rovda eski javobni qayta beradi. Baza sinovida ilova qayta ishga tushirilganda ham ishladi. |
| P12 | Umumiy o‘qishni replikaga berish. Bron qilgan brauzer cookie orqali 5 soniya asosiy bazadan o‘qiydi. |
| P12b | Ikki PostgreSQL bazasida PREPARE, bardavom qaror va COMMIT yoki ROLLBACK. Jarayon to‘xtatilgandagi qulf ko‘rsatildi. |
| P12c | Bron va outbox bir tranzaksiyada yoziladi. Saga pulni qaytaradi yoki operatorga uzatadi. Ikki mustaqil tahrir saqlanib, to‘qnashuv ko‘rsatiladi. |

## Himoyada chizmalarni shu tartibda oching

1. [UML chizmasi](diagrams.drawio). Mehmon va resepshnning 4 vazifasini ko‘rsating. Sequence sahifasida taklif etilgan bron qachon tekshirilishi va qachon saqlanishini ayting.
2. [Kontekst xaritasi](context-map.drawio). Xona katalogi Rooms’ga tegishli. Sana to‘qnashuvi Reservations qoidasidir. To‘lov va xabar o‘z modullariga tegishli.
3. [P12–P12c chizmalari](p12-architecture.drawio). Avval bir bron bo‘yicha ikki brauzerning javobini, so‘ng koordinator to‘xtaganda qulfni, oxirida ikki kelgan xabar va refund navbatini ko‘rsating.

## Ustoz so‘rashi mumkin bo‘lgan savollar

**Nega bir foydalanuvchi 200, boshqasi 404 olishi mumkin?** Cookie yozuvdan keyingi qisqa oynada asosiy bazani tanlaydi. Cookie’siz brauzer replikadan o‘qiydi, uning WAL qo‘llashi kechikkan bo‘lishi mumkin.

**2PC va saga orasidagi farq qanday?** 2PC oldindan tayyorlangan ikki tranzaksiyani yagona bardavom qaror bilan tugatadi. Saga alohida commit qilingan qadamlarni bajaradi, keyingi qadam ishlamasa, refund kabi kompensatsiya qo‘llaydi.

**Xabar ikki marta kelsa nima bo‘ladi?** Qabul qiluvchi event ID bo‘yicha yagona yozuv saqlaydi. Labda shu yozuv simulyatsiya qilingan email yetkazilganini anglatadi.

**Refund ham ishlamasa-chi?** Saga `NEEDS_REVIEW` bo‘ladi. Operator navbatni ko‘rib, provayder tiklangach amalni qayta bajarishi mumkin.

**To‘qnashuv qanday aniqlanadi?** Resepshn va telefon o‘z hisoblagichini oshiradi. Har biri boshqa komponentda oldinda bo‘lsa, ikkala variant saqlanadi.

## Tezkor test

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

P12, P12b va P12c’ning baza tajribalarini tegishli qo‘llanmalardagi buyruqlar bilan takrorlash mumkin. RabbitMQ orqali to‘liq yetkazish Docker muhitida alohida tekshiriladi.
