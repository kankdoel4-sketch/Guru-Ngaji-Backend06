from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
genai.configure(api_key=GEMINI_API_KEY)

@app.get("/")
def beranda():
    return {"pesan": "Backend AI Guru Ngaji Berjalan Normal!"}

@app.post("/evaluasi-suara")
async def evaluasi_suara(
    file: UploadFile = File(...),
    teks_benar: str = Form("")
):
    try:
        isi_file = await file.read()
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        perintah = f"""
        Tugas: Koreksi bacaan anak kecil yang sedang belajar mengaji.
        Teks yang seharusnya dibaca: {teks_benar}
        Instruksi:
        - Nilai apakah bacaan anak benar atau salah
        - Beri umpan balik yang ramah dan semangat
        - Jawab HANYA dalam format JSON:
        {{"benar": true/false, "skor": 0-100, "komentar_fita": "pesan singkat Fita", "komentar_salsa": "pesan singkat Salsa"}}
        """
        
        respons = model.generate_content([perintah, {"mime_type": "audio/mpeg", "data": isi_file}])
        teks_bersih = respons.text.replace("```json", "").replace("```", "").strip()
        
        import json
        hasil = json.loads(teks_bersih)
        return {"sukses": True, **hasil}
    
    except Exception as e:
        return {
            "sukses": False,
            "benar": False,
            "skor": 0,
            "komentar_fita": "Ayo coba lagi ya!",
            "komentar_salsa": "Tidak apa-apa, semangat!"
        }

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
