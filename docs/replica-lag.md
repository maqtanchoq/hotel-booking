# P12 — Replika kechikishi

Windows’dagi PostgreSQL 17.12 asosiy baza va haqiqiy streaming replikada ishga tushirildi. Replika nusxasi o‘chirilgan asosiy katalogdan tayyorlandi. Docker Compose fayli laboratoriya uchun berilgan.

Replikada WAL qo‘llash vaqtincha to‘xtatildi. Quyidagi o‘lchovlar ketma-ket uchta kichik yozuv guruhidan keyin asosiy bazadan olindi.

| Qo‘shilgan yozuv | replay_lag | Navbatdagi WAL, bayt |
| ---: | ---: | ---: |
| 128 | 803 ms | 143 736 |
| 256 | 1 180 ms | 166 376 |
| 512 | 1 444 ms | 211 592 |
| Replika yetib olgach | 444 ms | 0 |

```sql
SELECT state, sync_state, replay_lag,
       pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS bytes_behind
FROM pg_stat_replication;
```

WAL baytlari replikaga qancha ma’lumot qolganini ko‘rsatdi. Replika yetib olganida avvalgi vaqt o‘lchovi hali ko‘rinib turdi. Bo‘sh vaqtlar davomida `replay_lag` NULL bo‘lishi ham mumkin.

| Rejim | 5 ta bitta yozuvli commitning median vaqti |
| --- | ---: |
| `local` | 0,507 ms |
| `on`, sinxron replika bilan | 0,878 ms |
| `remote_apply`, sinxron replika bilan | 0,913 ms |

Asinxron rejimda replika o‘chirilganida GET asosiy bazadan javob oldi va POST muvaffaqiyatli o‘tdi. `remote_apply` rejimida replika o‘chirilganida tajriba yozuvi `SyncRep` holatida kutdi va boshqa sessiya uni ko‘rmadi. Replika qayta ishga tushganida yozuv ko‘rindi. Oxirida oqim yana `streaming / async` holatida tasdiqlandi. Vaqtlar shu kompyuterdagi loopback tarmog‘i uchun o‘lchangan.
