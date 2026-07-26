# OperatorX — Real Ovozli Agent Arxitekturasi

## Maqsad
Mijoz bilan **tabiiy ovozda** gaplasha oladigan AI agent (o'zbek male/female + rus + ingliz).

## Asosiy oqim (Pipeline)

```
Mijoz ovozi
    ↓
[STT]  Nutq → Matn
    ↓
[LLM + Agent]  O'ylash + Tool calling + Plan
    ↓
[Confirm]  (agar kerak bo'lsa — inson tasdiqi)
    ↓
[TTS]  Matn → Ovoz (male yoki female)
    ↓
Mijozga ovozli javob
```

## Hozirgi holat (v0.1)

- FastAPI backend ishga tushadi
- `/api/v1/voice/chat` — matnli test endpoint
- `/api/v1/voice/tts` — TTS placeholder
- `/api/v1/voice/stt` — STT placeholder
- WebSocket endpoint tayyor (real-time hali yo'q)

## Keyingi qadamlar

1. Real STT ulash (Whisper yoki boshqa)
2. Real TTS ulash (o'zbek male + female)
3. LLM + tool calling
4. Real-time WebSocket pipeline
5. Telefoniya (SIP / WebRTC)

## Papka tuzilmasi

```
backend/
├── app/
│   ├── main.py              ← kirish nuqtasi
│   ├── api/v1/
│   │   ├── health.py
│   │   └── voice.py         ← ovoz endpointlari
│   ├── core/
│   │   └── config.py
│   ├── services/
│   │   └── agent.py         ← asosiy agent mantiqi
│   ├── schemas/
│   │   └── voice.py
│   └── models/
├── requirements.txt
└── Dockerfile
```
