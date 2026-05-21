# =====================================================
#                    main.py
# =====================================================

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
import openai
import io
import wave

# =====================================================
#                    AYARLAR
# =====================================================

OPENAI_API_KEY = "AIzaSyAvMVxyp4ej-z6DF-Dw3HYyzVzTTfcJjjU"

openai.api_key = OPENAI_API_KEY

app = FastAPI()

# =====================================================
#                     TEST
# =====================================================

@app.get("/")
async def root():
    return {"status": "ok"}

# =====================================================
#                SES İŞLEME ENDPOINT
# =====================================================

@app.post("/process_audio")
async def process_audio(request: Request):

    audio_bytes = await request.body()

    # Gelen PCM verisini WAV yap
    wav_buffer = io.BytesIO()

    with wave.open(wav_buffer, "wb") as wav_file:

        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(16000)

        wav_file.writeframes(audio_bytes)

    wav_buffer.seek(0)

    # =================================================
    #                 WHISPER STT
    # =================================================

    transcript = openai.audio.transcriptions.create(
        model="whisper-1",
        file=("audio.wav", wav_buffer, "audio/wav")
    )

    user_text = transcript.text

    print("Kullanici:", user_text)

    # =================================================
    #                  CHATGPT
    # =================================================

    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Sen ESP32 üzerinde çalışan Türkçe sesli asistansın."
            },
            {
                "role": "user",
                "content": user_text
            }
        ]
    )

    ai_text = response.choices[0].message.content

    print("AI:", ai_text)

    # =================================================
    #                     TTS
    # =================================================

    speech = openai.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=ai_text,
        response_format="pcm"
    )

    # ESP32 direkt PCM oynatacak
    pcm_audio = speech.read()

    return StreamingResponse(
        io.BytesIO(pcm_audio),
        media_type="application/octet-stream"
    )
