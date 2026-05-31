"""AI 问答路由"""
from fastapi import APIRouter
from pydantic import BaseModel
from app.services import rag

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    query: str


@router.post("/")
def chat(req: ChatRequest):
    result = rag.ask(req.query)
    return result
