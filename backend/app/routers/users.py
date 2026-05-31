"""运维账号管理（增删改查）—— 仅 admin/operator 可访问"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db
from app.models.models import User, UserRole
from app.services.auth import hash_password, require_admin, require_operator, get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])


class UserCreate(BaseModel):
    username: str
    password: str
    full_name: str = ""
    email: str = ""
    phone: str = ""
    role: UserRole = UserRole.operator


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[UserRole] = None


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    email: str
    phone: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


@router.get("/", response_model=List[UserOut])
def list_users(
    keyword: Optional[str] = None,
    role: Optional[UserRole] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_operator),
):
    q = db.query(User)
    if keyword:
        q = q.filter(
            (User.username.contains(keyword)) | (User.full_name.contains(keyword))
        )
    if role:
        q = q.filter(User.role == role)
    return q.all()


@router.post("/", response_model=UserOut)
def create_user(req: UserCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(
        username=req.username,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
        email=req.email,
        phone=req.phone,
        role=req.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, req: UserUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    for field, value in req.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}")
def freeze_user(user_id: int, db: Session = Depends(get_db), current: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if user.id == current.id:
        raise HTTPException(status_code=400, detail="不能冻结自己")
    user.is_active = False
    db.commit()
    return {"message": "账号已冻结"}


@router.post("/{user_id}/activate")
def activate_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.is_active = True
    db.commit()
    return {"message": "账号已激活"}
