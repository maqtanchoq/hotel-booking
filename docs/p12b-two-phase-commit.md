# P12b — Ikki bazada ikki fazali commit

Bu lab bron va to‘lov uchun alohida PostgreSQL serverlarida ishlaydi. Asosiy bazaga `p12b_booking` va qaror jurnali, to‘lov bazasiga `p12b_payment` qo‘shiladi. Bu lab jadvallari kundalik HTTP bronlaridan ajratilgan.

```powershell
docker compose up -d db payments
$env:DATABASE_URL = 'postgresql://hotel:hotel-local@127.0.0.1:5432/hotel'
$env:PAYMENTS_DATABASE_URL = 'postgresql://hotel:hotel-local@127.0.0.1:5434/payments'
python -m labs.p12b setup
python -m labs.p12b naive --room R7 --night 2027-01-12 --cents -1
python -m labs.p12b atomic --room R7 --night 2027-01-13 --cents -1
python -m labs.p12b atomic --room R7 --night 2027-01-14 --crash prepared
python -m labs.p12b locks --id AMALIYOT_UUID
python -m labs.p12b recover --id AMALIYOT_UUID
```

Oxirgi tajribada dastur qasddan 70 kodi bilan to‘xtaydi. UUID chiqishning birinchi satridan olinadi. Tiklashni takrorlash xavfsiz. `--crash decided` uzoq muddatga yozilgan COMMIT qarori bilan chiqadi va tiklash ikkala bazani yakunlaydi.

| Tajriba | Kuzatuv |
| --- | --- |
| Alohida commit, to‘lov rad etildi | Bron bazasida 1 satr, to‘lov bazasida 0 |
| 2PC, to‘lov rad etildi | Har ikki bazada 0 |
| Ikki PREPARE’dan keyin jarayon to‘xtadi | Har ikki jadvalda RowExclusiveLock va tranzaksiyada ExclusiveLock. O‘sha xona va tun uchun raqib yozuvi 200 ms lock timeout bilan to‘xtadi |
| Qaror yozilishidan oldin tiklash | ABORT, har ikki bazada 0 |
| COMMIT qarori yozilgach tiklash | COMMIT, har ikki bazada 1 |

Native PostgreSQL 17.12 tajribasida har usul besh marta o‘lchandi. Birinchi sinov mediani odatiy usulda **134,582 ms**, 2PC’da **403,884 ms** chiqdi. Bu vaqtga lokal ulanishlar va qaror jurnalini yozish ham kiradi.

## ADR-007 — 2PC qayerda ishlatiladi?

Ikkala PostgreSQL biz boshqaradigan muhitda bo‘lib, bron va to‘lov yozuvlari bitta yakuniy qarorga bo‘ysunishi kerak bo‘lsa, 2PC ishlatilishi mumkin. Koordinator COMMIT qarorini ikkala PREPARE’dan keyin va birinchi COMMIT PREPARED’dan oldin saqlaydi. Fazalar oralig‘ida qulf ushlanadi va ikki mustaqil o‘qish ikkinchi faza tamom bo‘lguncha bir xil holatni ko‘rishi shart emas. Tashqi to‘lov provayderi va email uchun P12c’dagi saga va outbox ishlatiladi.

[2PC chizmasi](p12-architecture.drawio) · [Kurs materiali](https://teaching.ultimerinc.com/#/topics/P12b)
