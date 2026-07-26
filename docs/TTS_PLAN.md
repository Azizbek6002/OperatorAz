# TTS (Text-to-Speech) — Reja va holat

## Maqsad
O'zbek tilida **tabiiy erkak va ayol ovoz** + rus + ingliz.

## Hozirgi holat (v0.4)

✅ Provider abstraksiyasi
✅ PlaceholderTTSProvider (jim WAV)
✅ CoquiXTTSProvider — to'liq kod yozildi, model yuklansa ishlaydi
✅ Voice Registry — avtomatik topish + sifat filtri
✅ `create_tts_provider()` — eng yaxshi mavjud providerni tanlaydi
✅ `/api/v1/voice/voices` va `/status`

## Ovoz yuklash (tasdiqlangan struktura)

```
models/tts/
├── uz/
│   ├── male/     ← .wav fayllar
│   └── female/
├── ru/
│   ├── male/
│   └── female/
└── en/
    ├── male/
    └── female/
```

**Talablar:** kamida 3s, 16kHz+, mono/stereo, .wav

## Real model ulash (sen qiladigan qism)

1. Coqui TTS o'rnat:
   ```bash
   pip install TTS
   ```
2. Birinchi marta ishga tushganda model avtomatik yuklanadi (internet kerak).
3. Reference ovozlarni `models/tts/uz/male/` va `female/` ga yukla.
4. `/api/v1/voice/voices` orqali tekshir.
5. `/api/v1/voice/tts` ga so'rov yubor — real ovoz chiqadi.

## Fallback
Agar Coqui topilmasa → Placeholder (jim ovoz) ishlaydi. Xato bermaydi.
