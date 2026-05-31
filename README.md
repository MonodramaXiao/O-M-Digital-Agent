# 运维数字员工（Ops Digital Employee）

> 基于 RAG + 本地大语言模型（Ollama）的智能运维问答与工单管理系统

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)](https://fastapi.tiangolo.com)
[![Vue](https://img.shields.io/badge/Vue-3.4-brightgreen)](https://vuejs.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## 📚 文档索引

| 文档 | 说明 |
|------|------|
| [部署运行指南](docs/部署运行指南.md) | **从零开始**安装环境、部署服务、生产配置、问题排查 |
| [系统架构设计](docs/系统架构设计.md) | 技术选型、架构图、模块设计、数据模型、核心流程 |
| [API 接口文档](docs/API接口文档.md) | 所有 REST API 端点、请求/响应格式、示例 |
| [用户操作手册](docs/用户操作手册.md) | 各角色使用说明（普通用户/运维人员/管理员） |
| [环境配置模板](backend/.env.example) | 后端所有可配置项说明 |

---

## 项目结构

```
ops-digital-employee/
├── docs/                    # 📖 项目文档
│   ├── 系统架构设计.md
│   ├── API接口文档.md
│   └── 用户操作手册.md
├── backend/                 # 🐍 Python FastAPI 后端
│   ├── app/
│   │   ├── main.py          # 应用入口
│   │   ├── config.py        # 配置（Ollama 地址、模型名等）
│   │   ├── database.py      # SQLite 数据库
│   │   ├── models/          # 数据模型
│   │   ├── routers/         # 路由：auth / users / kb / tickets / chat
│   │   └── services/        # 业务：auth / rag（RAG+Ollama）
│   ├── .env.example         # 环境配置模板
│   └── requirements.txt
└── frontend/                # ⚡ Vue3 前端
    ├── src/
    │   ├── views/    # 页面：登录、注册、聊天、工单、后台管理
    │   ├── api/      # Axios 封装
    │   ├── stores/   # Pinia 状态管理
    │   └── router/   # 路由配置
    └── package.json
```

---

## 一、安装 Ollama 并拉取模型

1. 访问 https://ollama.com 下载安装 Ollama（Windows/macOS/Linux 均支持）
2. 拉取 DeepSeek 模型（按显存选择，7b 约需 8GB RAM）：
   ```bash
   ollama pull deepseek-r1:7b
   # 或更小的模型：
   ollama pull qwen2.5:3b
   ```
3. 确认 Ollama 服务运行在 http://localhost:11434

> 如果使用其他模型，修改 `backend/app/config.py` 中的 `OLLAMA_MODEL` 字段。

---

## 二、启动后端

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 安装依赖（首次约需 5-10 分钟，会下载嵌入模型）
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

首次启动会自动：
- 创建 SQLite 数据库 `ops.db`
- 创建默认管理员账号：`admin / admin123`
- 插入 5 条示例知识库 FAQ 并向量化

API 文档访问：http://localhost:8000/docs

---

## 三、启动前端

```bash
cd frontend

# 安装依赖
npm install

# 开发模式启动
npm run dev
```

浏览器访问：http://localhost:5173

---

## 四、系统功能说明

| 页面 | 路径 | 说明 |
|------|------|------|
| 智能问答（前台） | `/chat` | 任何人可使用，调用 RAG+Ollama |
| 提交工单 | `/ticket/new` | 无需登录，AI 自动预回复 |
| 登录 | `/login` | 管理员/运维人员登录 |
| 注册 | `/register` | 普通用户注册 |
| 工单管理 | `/admin/tickets` | 运维人员查看/处理工单，一键加入知识库 |
| 知识库管理 | `/admin/kb` | FAQ 增删改查，自动同步向量库 |
| 账号管理 | `/admin/users` | 仅 admin 可见，运维账号增删改查 |

---

## 五、默认账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |

**首次登录后请及时修改密码。**

---

## 六、常见问题

**Q: AI 回复显示"服务暂时不可用"？**
A: 检查 Ollama 是否运行（`ollama list`），以及 `config.py` 中模型名是否与已拉取的一致。

**Q: 嵌入模型下载很慢？**
A: 首次安装 `sentence-transformers` 时会自动下载 `BAAI/bge-small-zh-v1.5`（约 100MB），需要网络连接。可设置代理或手动下载放入 HuggingFace 缓存目录。

**Q: 如何更换更大的模型？**
A: 修改 `backend/app/config.py` 中 `OLLAMA_MODEL = "你的模型名"` 即可。
