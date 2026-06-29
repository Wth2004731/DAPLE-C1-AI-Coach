import json
from sqlalchemy.orm import Session
from models import MaterialFile, MaterialAnalysis

def get_material_by_id(db: Session, file_id: int):
    return db.query(MaterialFile).filter(MaterialFile.id == file_id).first()

def list_materials(db: Session):
    rows = db.query(MaterialFile).order_by(MaterialFile.id.desc()).all()
    return [
        {
            "id": r.id,
            "filename": r.filename,
            "file_type": r.file_type,
            "path": r.path,
            "text_length": len(r.extracted_text or ""),
            "created_at": r.created_at
        }
        for r in rows
    ]

def save_analysis(db: Session, file_id: int | None, analysis_type: str, result: dict):
    record = MaterialAnalysis(
        file_id=file_id,
        analysis_type=analysis_type,
        result_json=json.dumps(result, ensure_ascii=False)
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def get_latest_analysis(db: Session, analysis_type: str):
    row = db.query(MaterialAnalysis).filter(
        MaterialAnalysis.analysis_type == analysis_type
    ).order_by(MaterialAnalysis.id.desc()).first()

    if not row:
        return None

    return json.loads(row.result_json)

def get_all_analysis_history(db: Session):
    rows = db.query(MaterialAnalysis).order_by(MaterialAnalysis.id.desc()).all()
    return [
        {
            "id": r.id,
            "file_id": r.file_id,
            "analysis_type": r.analysis_type,
            "created_at": r.created_at,
            "result": json.loads(r.result_json)
        }
        for r in rows
    ]
