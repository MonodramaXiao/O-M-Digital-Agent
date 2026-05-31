"""工单（报障记录）路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.database import get_db
from app.models.models import Ticket, TicketStatus, User
from app.services.auth import get_current_user, require_operator
from app.services import rag

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


class TicketCreate(BaseModel):
    title: str
    description: str
    contact: str = ""


class TicketReply(BaseModel):
    operator_reply: str
    status: TicketStatus = TicketStatus.resolved


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    contact: str
    status: str
    ai_reply: str
    operator_reply: str
    assigned_to: Optional[int]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


@router.post("/", response_model=TicketOut)
def create_ticket(req: TicketCreate, db: Session = Depends(get_db)):
    """任何人都可以提交工单（含匿名）"""
    # 先让 AI 尝试回答
    ai_result = rag.ask(req.description)
    ai_reply = ai_result["answer"]

    ticket = Ticket(
        title=req.title,
        description=req.description,
        contact=req.contact,
        ai_reply=ai_reply,
        status=TicketStatus.open,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/", response_model=List[TicketOut])
def list_tickets(
    status: Optional[TicketStatus] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_operator),
):
    q = db.query(Ticket)
    if status:
        q = q.filter(Ticket.status == status)
    if keyword:
        q = q.filter((Ticket.title.contains(keyword)) | (Ticket.description.contains(keyword)))
    return q.order_by(Ticket.created_at.desc()).all()


@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int, db: Session = Depends(get_db), _: User = Depends(require_operator)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    return ticket


@router.post("/{ticket_id}/reply")
def reply_ticket(
    ticket_id: int,
    req: TicketReply,
    db: Session = Depends(get_db),
    current: User = Depends(require_operator),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    ticket.operator_reply = req.operator_reply
    ticket.status = req.status
    ticket.assigned_to = current.id
    db.commit()
    return {"message": "回复成功"}


@router.post("/{ticket_id}/add-to-kb")
def add_ticket_to_kb(
    ticket_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(require_operator),
):
    """将已解决工单加入知识库"""
    from app.models.models import KBEntry
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    if not ticket.operator_reply:
        raise HTTPException(status_code=400, detail="请先填写人工回复再加入知识库")

    entry = KBEntry(
        question=ticket.description,
        answer=ticket.operator_reply,
        category="工单归档",
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    rag.add_kb_entry(entry.id, entry.question, entry.answer, entry.category)
    return {"message": "已加入知识库", "kb_id": entry.id}
