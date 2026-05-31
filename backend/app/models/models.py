from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    operator = "operator"  # 运维人员（后台）
    user = "user"           # 普通报障用户


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    hashed_password = Column(String(256), nullable=False)
    full_name = Column(String(128), default="")
    email = Column(String(128), default="")
    phone = Column(String(32), default="")
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class TicketStatus(str, enum.Enum):
    open = "open"
    processing = "processing"
    resolved = "resolved"
    closed = "closed"


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(256), nullable=False)
    description = Column(Text, nullable=False)
    contact = Column(String(128), default="")
    status = Column(Enum(TicketStatus), default=TicketStatus.open, nullable=False)
    ai_reply = Column(Text, default="")        # AI 给出的建议回复
    operator_reply = Column(Text, default="")  # 人工回复
    assigned_to = Column(Integer, nullable=True)  # 运维人员 user id
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class KBEntry(Base):
    """知识库 FAQ 条目（同时会被向量化存入 ChromaDB）"""
    __tablename__ = "kb_entries"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(128), default="通用")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
