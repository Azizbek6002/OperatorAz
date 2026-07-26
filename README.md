# OperatorX — AI Operator ishlab chiqarish platformasi

Yuqori sifatli ovozli AI Operatorlarni yaratish, baholash va keyin sotish uchun platforma.

**Hozirgi rejim:** Faqat Super Admin

---

## Tezkor ishga tushirish

### 1. Talablar
- Python 3.10+
- pip

### 2. O'rnatish va ishga tushirish

```bash
# Loyihani oching
cd OperatorX   # yoki yuklab olgan papka

# Backend
cd backend
python -m venv .venv

# Windows:
.venv\Scripts\activate

# Linux / Mac:
source .venv/bin/activate

pip install -r requirements.txt

# Ishga tushirish
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Brauzerda oching: **http://localhost:8000/docs**

### 3. Super Admin kirish

**Token (tavsiya):**
```
X-Admin-Token: opx-super-admin-token-7f3a9c2e1b8d4f6a
```

**Yoki Basic Auth:**
- Username: `superadmin`
- Password: `OpX_Super_2026_Secure!`

Swagger (`/docs`) da **Authorize** tugmasini bosing va yuqoridagilardan birini kiriting.

---

## Asosiy ishlatish tartibi

### 1. Audio yuklash
`POST /api/v1/admin/voices/upload`

- `file` — .wav (tavsiya)
- `language` — uz / ru / en
- `gender` — male / female

Fayl avtomatik `models/tts/{language}/{gender}/` ga tushadi va sifat tekshiriladi.

### 2. Operator yaratish
`POST /api/v1/admin/operators`

```json
{
  "name": "O'zbek Ayol Operator v1",
  "language": "uz",
  "gender": "female",
  "style": "friendly",
  "description": "Tabiiy va do'stona ovoz"
}
```

### 3. Baholash + hisobot
`POST /api/v1/admin/operators/{id}/evaluate`

Hisobot ham `operators/{id}_report.md` fayliga saqlanadi.

### 4. Boshqa endpointlar
- `GET /api/v1/admin/me` — kirishni tekshirish
- `GET /api/v1/admin/voices` — yuklangan ovozlar
- `GET /api/v1/admin/operators` — barcha Operatorlar
- `GET /api/v1/admin/operators/{id}/report` — hisobot

---

## Papka tuzilmasi

```
OperatorX/
├── backend/                 # FastAPI ilova
├── models/tts/              # Reference ovozlar (shu yerga yuklanadi)
│   ├── uz/male/
│   ├── uz/female/
│   ├── ru/...
│   └── en/...
├── operators/               # Yaratilgan Operatorlar + hisobotlar
├── docs/                    # Hujjatlar
├── scripts/run_backend.sh
├── maqsad.md
├── tasks.md
└── README.md
```

---

## Muhim eslatmalar

- Hozircha **real TTS/STT modellari** ulanmagan (kod tayyor, model yuklash keyin).
- Audio yuklash va Operator yaratish + baholash **to'liq ishlaydi**.
- Sifat filtri: kamida 3 soniya, 16kHz+, .wav tavsiya etiladi.

---

## Super Admin ma'lumotlari (yana bir marta)

| Usul       | Qiymat                                      |
|------------|---------------------------------------------|
| Token      | `opx-super-admin-token-7f3a9c2e1b8d4f6a`   |
| Username   | `superadmin`                                |
| Password   | `OpX_Super_2026_Secure!`                    |

**Hech kimga bermang.**

---

## Super Admin Frontend (qulay interfeys)

Swagger o‘rniga oddiy panel ishlatishingiz mumkin:

1. Backendni ishga tushiring (`uvicorn` yoki `./start.sh`)
2. `frontend/index.html` faylini brauzerda oching
3. Tokenni kiriting (avtomatik to‘ldirilgan)
4. Ovoz yuklang, Operator yarating, baholang

**To‘g‘ridan-to‘g‘ri ochish:**
```
frontend/index.html
```
