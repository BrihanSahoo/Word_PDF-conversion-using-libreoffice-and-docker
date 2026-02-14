from fastapi import FastAPI,UploadFile,File,HTTPException

from fastapi.responses import FileResponse

import os

import shutil

import subprocess

import uuid

app = FastAPI()

UPLOAD_DIR = "temp"

os.makedirs(UPLOAD_DIR,exist_ok=True)

@app.get("/")

def root():
    return {
        "message":"Word to pdf API running"
    }
    
@app.post("/convert")
async def convert(file:UploadFile=File(...)):
    if not file.filename.lower().endswith(".docx"):
        raise HTTPException(status_code=400,detail="Only word file are allowed")
    
    unique_id = str(uuid.uuid4())
    input_path = os.path.join(UPLOAD_DIR,"f{unique_id}.docx")
    output_path = os.path.join(UPLOAD_DIR,"f{unique_id}.pdf")
    
    with open(input_path,"wb") as buffer:
        shutil.copyfileobj(file.file,buffer)
        
    try:
        subprocess.run(
            [
                "soffice",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                UPLOAD_DIR,
                input_path
            ],
            check=True
        )

        if not os.path.exists(output_path):
            raise Exception("Conversion failed")

        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="converted.pdf"
        )

    except subprocess.CalledProcessError:
        raise HTTPException(status_code=500, detail="Conversion failed")

    finally:
        if os.path.exists(input_path):
            os.remove(input_path)
