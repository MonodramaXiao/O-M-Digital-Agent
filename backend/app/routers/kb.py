"""知识库管理路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db
from app.models.models import KBEntry, User
from app.services.auth import require_operator, get_current_user
from app.services import rag

router = APIRouter(prefix="/api/kb", tags=["knowledge-base"])


class KBCreate(BaseModel):
    question: str
    answer: str
    category: str = "通用"


class KBUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    category: Optional[str] = None


class KBOut(BaseModel):
    id: int
    question: str
    answer: str
    category: str
    is_active: bool

    class Config:
        from_attributes = True


@router.get("/", response_model=List[KBOut])
def list_kb(keyword: Optional[str] = None, category: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(KBEntry).filter(KBEntry.is_active == True)
    if keyword:
        q = q.filter((KBEntry.question.contains(keyword)) | (KBEntry.answer.contains(keyword)))
    if category:
        q = q.filter(KBEntry.category == category)
    return q.all()


@router.post("/", response_model=KBOut)
def create_kb(req: KBCreate, db: Session = Depends(get_db), _: User = Depends(require_operator)):
    entry = KBEntry(question=req.question, answer=req.answer, category=req.category)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    # 同步到向量库
    rag.add_kb_entry(entry.id, entry.question, entry.answer, entry.category)
    return entry


@router.put("/{entry_id}", response_model=KBOut)
def update_kb(entry_id: int, req: KBUpdate, db: Session = Depends(get_db), _: User = Depends(require_operator)):
    entry = db.query(KBEntry).filter(KBEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="条目不存在")
    for field, value in req.model_dump(exclude_none=True).items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    # 删旧向量，重建
    rag.delete_kb_entry(entry_id)
    rag.add_kb_entry(entry.id, entry.question, entry.answer, entry.category)
    return entry


@router.delete("/{entry_id}")
def delete_kb(entry_id: int, db: Session = Depends(get_db), _: User = Depends(require_operator)):
    entry = db.query(KBEntry).filter(KBEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="条目不存在")
    entry.is_active = False
    db.commit()
    rag.delete_kb_entry(entry_id)
    return {"message": "已删除"}
