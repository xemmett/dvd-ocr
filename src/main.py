import os
import json
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from paddleocr import PaddleOCR
from openai import OpenAI
from imdb import Cinemagoer
from datetime import datetime

class MovieExtractor:
    """
    Extracts clean movie titles from OCR text using OpenAI's ChatGPT.
    """
    def __init__(self, api_key: str = None, model: str = "gpt-4.1", temperature: float = 1.0):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY must be set")
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.temperature = temperature

    def extract(self, ocr_texts: list[str]) -> list[str]:
        sys = (
            "You are an intelligent assistant. Given a list of noisy OCR words extracted from DVD covers, "
            "identify and return clean movie titles, merging split titles and correcting typos. "
            "Ignore non-title text like age ratings or production labels. "
            "Respond with ONLY a JSON object: {\"movies\": [\"Title1\",\"Title2\",…]}"
        )
        user = f"OCR texts:\n{ocr_texts}"
        resp = self.client.responses.create(
            model=self.model,
            instructions=sys,
            input=user,
            temperature=self.temperature
        )
        content = resp.output_text.replace('```json','').replace('```','').strip()
        print(f"ChatGPT response: {content}")
        try:
            return json.loads(content)["movies"]
        except Exception:
            return [line.strip('- ').strip() for line in content.splitlines() if line.strip()]

class OCRProcessor:
    """
    Wrapper for PaddleOCR to extract text from images.
    """
    def __init__(self):
        self.ocr = PaddleOCR(
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False
        )

    def recognize(self, image_path: str, score_thresh: float = 0.9) -> list[str]:
        result = self.ocr.predict(image_path, text_rec_score_thresh=score_thresh)
        texts: list[str] = []
        for res in result:
            rec_texts, rec_scores = res['rec_texts'], res['rec_scores']
            texts.extend([t for t,s in zip(rec_texts, rec_scores) if s>=score_thresh])
            print(f"Recognized {len(rec_texts)} texts with scores >= {score_thresh}")
        return texts

app = FastAPI()
ocr_p = OCRProcessor()
extractor = MovieExtractor()
ia = Cinemagoer()

@app.post("/process-image")
async def process_image(file: UploadFile = File(...), score_thresh: float = 0.9):
    """
    Upload an image file, run OCR, extract movie titles, and fetch IMDb metadata.
    Returns JSON { "movies": [ {title, year, rating, ...}, ... ] }
    """
    suffix = os.path.splitext(file.filename)[1] or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        data = await file.read()
        tmp.write(data)
        path = tmp.name
    try:
        texts = ocr_p.recognize(path, score_thresh=score_thresh)
        titles = extractor.extract(texts)
        movies_md = []
        for idx, t in enumerate(titles):
            res = ia.search_movie(t)
            print(f"Searching for movie: {t} -> Found {len(res)} results")
            if not res: continue
            m = ia.get_movie(res[0].movieID)
            movies_md.append({
                "id":        idx + 1,
                "imdb_id":   m.get("imdbID") or "N/A",
                "title":     m.get("title")    or "Untitled",
                "year":      m.get("year")     or datetime.now().year,
                "kind":      m.get("kind")     or "movie",
                "rating":    m.get("rating") is not None and m.get("rating") or 0,
                "votes":     m.get("votes")  is not None and m.get("votes")  or 0,
                "genre":    m.get("genres")   or ["Unknown"],
                "director": ([d["name"] for d in m.get("directors", [{"name":"Unknown"}])])[0],
                "cast":      [c["name"] for c in m.get("cast") or []][:5],
                "description":      (m.get("plot") or ["No description available."])[0],
                "runtime":   m.get("runtime")  or 0,
                "languages": m.get("languages") or [],
                "countries": m.get("countries") or [],
                "poster": m.get("cover url") or "https://images.pexels.com/photos/33129/popcorn-movie-party-entertainment.jpg?auto=compress&cs=tinysrgb&w=400",
            })
        return JSONResponse({"movies": movies_md})
    except Exception as e:
        raise HTTPException(500, detail=str(e))
    finally:
        try: os.unlink(path)
        except: pass

if __name__ == "__main__":
    import uvicorn
    # Use import string for reload to work
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
