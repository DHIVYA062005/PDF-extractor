
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pdfplumber
import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import camelot
import tempfile

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/extract/")
async def extract_pdf(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        try:
            with pdfplumber.open(tmp_path) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        except Exception as e:
            text = f"error: {str(e)}"

        try:
            tables = camelot.read_pdf(tmp_path, pages="all")
            table_data = [t.df.to_json() for t in tables]
        except Exception as e:
            table_data = f"error: {str(e)}"

        try:
            doc = fitz.open(tmp_path)
            image_texts = []
            for page in doc:
                for img in page.get_images(full=True):
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n < 5:
                        img_pil = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        text = pytesseract.image_to_string(img_pil)
                        image_texts.append(text)
            img_text = "\n".join(image_texts)
        except Exception as e:
            img_text = f"error: {str(e)}"

        return JSONResponse(content={
            "text": text,
            "tables": table_data,
            "images": img_text
        })
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)
