from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import MaterialFile
from services.pdf_service import save_upload_file, extract_pdf_text

router = APIRouter(prefix="/api/materials", tags=["materials"])

@router.post("/upload")
def upload_material(
    file: UploadFile = File(...),
    file_type: str = Form(...),
    db: Session = Depends(get_db)
):
    path = save_upload_file(file, file_type)

    if file.filename.lower().endswith(".pdf"):
        text = extract_pdf_text(path)
    else:
        text = ""

    material = MaterialFile(
        filename=file.filename,
        file_type=file_type,
        path=path,
        extracted_text=text
    )

    db.add(material)
    db.commit()
    db.refresh(material)

    return {
        "status": "ok",
        "file_id": material.id,
        "filename": material.filename,
        "file_type": material.file_type,
        "path": material.path,
        "text_length": len(text)
    }


@router.get("/")
def list_materials(db: Session = Depends(get_db)):
    files = db.query(MaterialFile).order_by(MaterialFile.id.desc()).all()
    return [
        {
            "id": f.id,
            "filename": f.filename,
            "file_type": f.file_type,
            "text_length": len(f.extracted_text or ""),
            "created_at": f.created_at
        }
        for f in files
    ]
