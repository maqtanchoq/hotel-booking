# ADR-006 — Replikadan o‘qish va yaqindagi yozuvni ko‘rsatish

**Holat:** qabul qilingan.

**Vaziyat.** Bron sahifalarini o‘qish yukini replikaga berish mumkin. P12 tajribasida WAL qo‘llash to‘xtatilganda nusxa 211 592 baytgacha ortda qoldi.

**Qaror.** Bron yaratish, bekor qilish va bandlik qoidasi asosiy PostgreSQL bazasida ishlaydi. Bron tafsiloti odatda replikadan olinadi. Muvaffaqiyatli yozuv javobi imzolangan `hotel-wrote-at` cookie’sini beradi. Besh soniya davomida shu brauzer bron tafsilotini asosiy bazadan oladi. Replika bilan ulanish xatosida asosiy bazaga qaytiladi. Replikadagi 404 o‘sha manbadan javob bo‘lib qoladi. Javob manbasi `Hotel-Read-From` sarlavhasida ko‘rsatiladi.

**Oqibatlar.** Bron yangi qurilmada yoki besh soniyadan ortiq kechikishda vaqtincha ko‘rinmasligi mumkin. Bir nechta API jarayonida `HOTEL_COOKIE_SECRET` qiymati bir xil bo‘lishi kerak. Izlash Redis orqali javob berishi mumkin. Muvaffaqiyatli yozuv kesh avlodini almashtiradi, avlod yangilanmay qolgan holatda 30 soniyalik TTL eskirish oynasini chegaralaydi. Replika ishlamay qolgan asosiy bazani avtomatik almashtirmaydi.

**Ko‘rib chiqilgan variantlar.** Barcha o‘qishlarni asosiy bazada olib borish soddaroq va yukni asosiy bazaga yig‘adi. Har commitda replikani kutish tarmoq kechikishini qo‘shadi va replika uzilganda yozuvni to‘sishi mumkin. Har mijozga WAL pozitsiyasi berish aniqroq, ammo pozitsiya tokenini saqlash va solishtirishni talab qiladi.
