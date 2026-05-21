import os
from fastapi import FastAPI, Request, Response
import google.generativeai as genai
from gtts import gTTS

app = FastAPI()

# Render panelinde tanımladığınız Gemini API anahtarını çeker
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

SYSTEM_INSTRUCTION = (
    "You are Trinity from The Matrix. Respond in a brief, laconic, and focused style. "
    "Use technical terms where appropriate. Keep it mission-critical. Respond in Turkish language."
)

@app.post("/process_audio")
async def process_audio(request: Request):
    audio_data = await request.body()
    
    if not audio_data:
        return Response(content="Ses verisi alinamadi", status_code=400)
        
    # Gelen ham sesi geçici olarak kaydet
    with open("input.pcm", "wb") as f:
        f.write(audio_data)
        
    try:
        # Gemini 1.5 Flash ile sesi analiz et
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SYSTEM_INSTRUCTION
        )
        
        # Sesi buluta yükle ve yanıt üret
        audio_file = genai.upload_file(path="input.pcm", mime_type="audio/pcm")
        response = model.generate_content([audio_file, "Sesi dinle ve Trinity olarak Türkçe cevap ver."])
        
        trinity_text = response.text
        print(f"Trinity Yaniti: {trinity_text}")
        
        # ÜCRETSİZ TTS: Gemini'ın verdiği yazılı yanıtı Google TTS ile sese çevir
        tts = gTTS(text=trinity_text, lang='tr')
        tts.save("response.mp3")
        
        # NOT: ESP32'nin çalabilmesi için ham pcm/wav formatı gerekir. 
        # Basitlik ve hız açısından, üretilen ses dosyasını okuyup ESP32'ye gönderiyoruz.
        with open("response.mp3", "rb") as f:
            return Response(content=f.read(), media_type="audio/mpeg")
            
    except Exception as e:
        print(f"Hata: {str(e)}")
        return Response(content=str(e), status_code=500)
