from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.models import models  # noqa: ensure tables are created
from app.routers import auth, users, kb, tickets, chat
from app.services.auth import hash_password
from app.database import SessionLocal
from app.models.models import User, UserRole, KBEntry
from app.services import rag

Base.metadata.create_all(bind=engine)

app = FastAPI(title="运维数字员工", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(kb.router)
app.include_router(tickets.router)
app.include_router(chat.router)


@app.on_event("startup")
def seed_data():
    """首次启动时插入默认管理员和示例知识库"""
    db = SessionLocal()
    try:
        # 默认管理员
        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(
                username="admin",
                hashed_password=hash_password("admin123"),
                full_name="系统管理员",
                role=UserRole.admin,
            ))
            db.commit()

        # 示例知识库条目
        if db.query(KBEntry).count() == 0:
            sample_faqs = [
                ("账号冻结怎么处理？", "通过自助方式访问 http://selfservice.example.com 或拨打热线 400-800-0000 申请解冻。", "账号管理"),
                ("忘记密码如何重置？", '访问登录页点击"忘记密码"，输入注册邮箱，系统将发送重置链接。', "账号管理"),
                ("VPN 连接失败怎么办？", "1. 检查网络连通性；2. 重启 VPN 客户端；3. 确认账号有效期未过期；4. 联系网络运维组。", "网络"),
                ("服务器磁盘空间不足告警如何处理？", "登录服务器执行 df -h 确认具体目录，清理日志文件或扩容磁盘。", "服务器运维"),
                ("如何申请新建服务器账号？", "提交运维工单，填写申请人、用途、权限级别，由管理员审批后创建。", "账号管理"),
            ]
            entries = []
            for q, a, cat in sample_faqs:
                entry = KBEntry(question=q, answer=a, category=cat)
                db.add(entry)
                entries.append((entry, q, a, cat))
            db.commit()
            # 同步向量库
            for entry, q, a, cat in entries:
                db.refresh(entry)
                rag.add_kb_entry(entry.id, q, a, cat)
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "运维数字员工 API 正常运行"}
