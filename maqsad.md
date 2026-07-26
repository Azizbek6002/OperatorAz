# OperatorX — Yuqori sifatli AI Operator ishlab chiqarish platformasi

**Loyiha nomi (vaqtincha):** OperatorX  
**Asosiy maqsad:**  
Yuqori sifatli, tabiiy ovozli AI Operatorlarni (o‘zbek male/female + rus + ingliz) yaratish, baholash va keyinchalik sotish.

## Yangi pozitsiya (2026-07-25)

Bu oddiy CRM emas.  
Bu — **AI Operator ishlab chiqarish fabrikasi**.

### Asosiy oqim

1. **Super Admin** (hozircha faqat sen) tizimga kiradi.
2. Sifatli audio materiallarni yuklaydi (`models/tts/{lang}/{gender}/`).
3. Sistema:
   - Ovozlarni avtomatik tekshiradi (sifat filtri)
   - Modelni o‘qitadi / moslashtiradi (fine-tune / voice adaptation)
   - Tayyor **Operator** profilini chiqaradi
4. Har bir Operator uchun **baholash hujjati** yoziladi (kuchli va zaif tomonlari).
5. Tayyor Operatorlar keyinroq bozorga chiqariladi va sotiladi.

### Farqlovchi xususiyatlar

- O‘zbek tilida eng tabiiy male va female ovoz
- Faqat sifatli materiallardan o‘qitilgan Operatorlar
- Har bir Operator alohida “mahsulot” sifatida baholanadi va hujjatlashtiriladi
- Keyinchalik mijozlar o‘z ovozlarini ham yuklab, shaxsiy Operator buyurtma qilishi mumkin (kelajak)

## Hozirgi bosqich (Super Admin only)

- Faqat Super Admin kirishi mumkin
- Audio yuklash + sifat nazorati
- Model o‘qitish pipeline’i (hozircha skelet)
- Operator profili yaratish
- Baholash hujjati generatsiyasi

## Keyingi bosqichlar

1. Real fine-tuning / voice cloning ishlatish
2. Operatorlarni test qilish muhiti
3. Baholash mezonlarini avtomatlashtirish
4. Sotuvga chiqarish (katalog, narxlash, litsenziya)
5. Multi-tenant (mijozlar o‘z Operatorlarini buyurtma qilishi)

## Texnik stack (o‘zgarishsiz asos)

- Backend: FastAPI
- TTS: Coqui XTTS + Voice Registry
- STT: faster-whisper
- Keyinroq: fine-tuning pipeline, PostgreSQL, Auth (Super Admin)

---

**Muhim:**  
Hozirgi barcha kod va struktura shu yangi maqsadga xizmat qiladi.  
CRM va omnikanal qismlar keyinroq, Operatorlar sifati yetarli darajaga yetganda qo‘shiladi.
