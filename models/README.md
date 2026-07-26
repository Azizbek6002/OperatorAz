# Models & Voices papkasi

Bu yerga TTS uchun **reference ovozlarni** yuklaysiz.

## Qanday yuklash kerak?

### Variant 1 (tavsiya) — strukturli

```
models/tts/
├── uz/
│   ├── male/
│   │   └── speaker1.wav      ← o'zbek erkak ovoz
│   └── female/
│       └── speaker1.wav      ← o'zbek ayol ovoz
├── ru/
│   ├── male/
│   └── female/
└── en/
    ├── male/
    └── female/
```

### Variant 2 — oddiy

```
voices/
├── uz_male_01.wav
├── uz_female_speaker.wav
├── ru_male.wav
└── ...
```

Fayl nomida `uz`/`ru`/`en` va `male`/`female` (yoki `erkak`/`ayol`) bo‘lishi kerak.

## Sifat talablari (avtomatik tekshiriladi)

| Talab              | Minimal          | Ideal          |
|--------------------|------------------|----------------|
| Format             | .wav             | .wav           |
| Davomiylik         | 3 soniya         | 5–15 soniya    |
| Sample rate        | 16 000 Hz        | 22 050 Hz+     |
| Kanallar           | 1 yoki 2         | 1 (mono)       |
| Sifat balli        | ≥ 60             | 80+            |

**Faqat sifatli deb topilgan ovozlar ishlatiladi.**

## Tavsiyalar

- Ovoz **toza**, shovqinsiz, bitta odam gapirayotgan bo‘lsin
- Gap to‘liq jumlalar bilan aytilgan bo‘lsin (raqamlar, ismlar ham)
- Erkak va ayol uchun alohida fayl
- Bir nechta variant yuklasangiz — sistema eng yaxshisini tanlaydi

Yuklab bo‘lgach `/api/v1/voice/voices` endpoint orqali tekshirib ko‘ring.
