# 运维数字员工 —— API 接口文档

**Base URL**：`http://localhost:8000`  
**API 版本**：v1.0.0  
**在线文档**：http://localhost:8000/docs（Swagger UI，服务启动后可用）

---

## 认证说明

除 `POST /api/auth/login`、`POST /api/auth/register`、`POST /api/tickets/`（提交工单）、`GET /api/kb/`（查看知识库）、`POST /api/chat/` 外，所有接口需携带 JWT Token。

**请求 Header：**
```
Authorization: Bearer <access_token>
```

**权限级别：**
- `public`：无需登录
- `operator`：需要 operator 或 admin 角色
- `admin`：仅 admin 角色

---

## 一、认证模块 `/api/auth`

### 1.1 用户登录

```
POST /api/auth/login
权限：public
Content-Type: application/x-www-form-urlencoded
```

**请求参数（Form）：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ✓ | 用户名 |
| password | string | ✓ | 密码 |

**响应示例：**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "role": "admin",
  "username": "admin"
}
```

**错误码：**
- `401`：用户名或密码错误
- `403`：账号已被冻结

---

### 1.2 用户注册

```
POST /api/auth/register
权限：public
Content-Type: application/json
```

**请求体：**
```json
{
  "username": "zhangsan",
  "password": "mypassword123",
  "full_name": "张三",
  "email": "zhangsan@example.com",
  "phone": "13800138000"
}
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ✓ | 用户名（唯一） |
| password | string | ✓ | 密码 |
| full_name | string | | 姓名 |
| email | string | | 邮箱 |
| phone | string | | 手机号 |

**响应：**
```json
{"message": "注册成功"}
```

**错误码：**
- `400`：用户名已存在

---

### 1.3 获取当前用户信息

```
GET /api/auth/me
权限：已登录用户
```

**响应示例：**
```json
{
  "id": 1,
  "username": "admin",
  "full_name": "系统管理员",
  "email": "",
  "phone": "",
  "role": "admin",
  "is_active": true
}
```

---

## 二、用户管理 `/api/users`

### 2.1 获取用户列表

```
GET /api/users/
权限：admin
```

**查询参数：**

| 参数 | 类型 | 说明 |
|------|------|------|
| keyword | string | 按用户名/姓名搜索 |

**响应：**
```json
[
  {
    "id": 1,
    "username": "admin",
    "full_name": "系统管理员",
    "email": "",
    "phone": "",
    "role": "admin",
    "is_active": true
  }
]
```

---

### 2.2 创建用户

```
POST /api/users/
权限：admin
```

**请求体：**
```json
{
  "username": "ops_user1",
  "password": "ops123456",
  "full_name": "运维员工一",
  "email": "ops1@example.com",
  "phone": "13900000001",
  "role": "operator"
}
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| role | string | | `admin` / `operator` / `user`，默认 `user` |

---

### 2.3 更新用户

```
PUT /api/users/{user_id}
权限：admin
```

请求体字段均为可选，只传需要修改的字段。

---

### 2.4 删除用户

```
DELETE /api/users/{user_id}
权限：admin
```

**响应：**
```json
{"message": "已删除"}
```

---

### 2.5 启用/禁用账号

```
POST /api/users/{user_id}/toggle-active
权限：admin
```

**响应：**
```json
{"is_active": false}
```

---

## 三、知识库 `/api/kb`

### 3.1 查询知识库列表

```
GET /api/kb/
权限：public
```

**查询参数：**

| 参数 | 类型 | 说明 |
|------|------|------|
| keyword | string | 按问题/答案关键词搜索 |
| category | string | 按分类筛选 |

**响应示例：**
```json
[
  {
    "id": 1,
    "question": "账号冻结怎么处理？",
    "answer": "通过自助方式访问 http://selfservice.example.com...",
    "category": "账号管理",
    "is_active": true
  }
]
```

---

### 3.2 新增知识库条目

```
POST /api/kb/
权限：operator
```

**请求体：**
```json
{
  "question": "如何重启 Nginx？",
  "answer": "执行 systemctl restart nginx 或 nginx -s reload",
  "category": "服务器运维"
}
```

新增后自动同步到 ChromaDB 向量库。

---

### 3.3 更新知识库条目

```
PUT /api/kb/{entry_id}
权限：operator
```

请求体字段均为可选。更新后自动更新 ChromaDB 中对应向量。

---

### 3.4 删除知识库条目

```
DELETE /api/kb/{entry_id}
权限：operator
```

删除时同步从 ChromaDB 中移除向量。

---

## 四、工单管理 `/api/tickets`

### 4.1 提交工单

```
POST /api/tickets/
权限：public（支持匿名）
```

**请求体：**
```json
{
  "title": "无法连接 VPN",
  "description": "今天早上开始 VPN 客户端连接失败，错误代码 800",
  "contact": "zhangsan@example.com 或 13800138000"
}
```

**响应示例：**
```json
{
  "id": 42,
  "title": "无法连接 VPN",
  "description": "今天早上开始 VPN 客户端连接失败，错误代码 800",
  "contact": "zhangsan@example.com 或 13800138000",
  "status": "open",
  "ai_reply": "您好，根据您的描述，VPN 连接失败可能由以下原因导致：\n1. 网络连通性问题...",
  "operator_reply": "",
  "assigned_to": null,
  "created_at": "2026-04-30T10:30:00"
}
```

> 提交后 AI 会立即生成预回复，`ai_reply` 字段为 AI 初步解决方案。

---

### 4.2 获取工单列表

```
GET /api/tickets/
权限：operator
```

**查询参数：**

| 参数 | 类型 | 说明 |
|------|------|------|
| status | string | `open` / `processing` / `resolved` / `closed` |
| keyword | string | 按标题/描述关键词搜索 |

---

### 4.3 获取工单详情

```
GET /api/tickets/{ticket_id}
权限：operator
```

---

### 4.4 回复工单（运维人员处理）

```
POST /api/tickets/{ticket_id}/reply
权限：operator
```

**请求体：**
```json
{
  "operator_reply": "已排查，原因为 VPN 账号过期，已为您续期，请重新连接。",
  "status": "resolved"
}
```

| status | 说明 |
|--------|------|
| `processing` | 处理中 |
| `resolved` | 已解决 |
| `closed` | 已关闭 |

---

### 4.5 将工单加入知识库

```
POST /api/tickets/{ticket_id}/add-to-kb
权限：operator
```

将该工单的 `description` 作为问题、`operator_reply` 作为答案入库，自动向量化。

**响应：**
```json
{"message": "已加入知识库", "kb_id": 15}
```

---

## 五、智能对话 `/api/chat`

### 5.1 发起对话

```
POST /api/chat/
权限：public
Content-Type: application/json
```

**请求体：**
```json
{
  "query": "服务器内存占用过高怎么排查？"
}
```

**响应示例：**
```json
{
  "answer": "排查服务器内存占用过高的步骤：\n1. 使用 `free -h` 查看内存使用概况...",
  "has_context": true
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| answer | string | AI 生成的回答 |
| has_context | boolean | 是否从知识库中检索到相关内容 |

> `has_context=false` 时，AI 仅依靠自身知识回答，建议提醒用户如无法解决可提交工单。

---

## 六、通用错误码

| HTTP 状态码 | 含义 |
|-------------|------|
| 200 | 请求成功 |
| 400 | 请求参数错误 |
| 401 | 未认证（Token 缺失或无效） |
| 403 | 无权限（角色不足或账号被禁用） |
| 404 | 资源不存在 |
| 422 | 请求体格式错误（Pydantic 校验失败） |
| 500 | 服务器内部错误（通常是 LLM/数据库异常） |

**错误响应格式：**
```json
{
  "detail": "错误描述信息"
}
```

---

## 七、接口调用示例（curl）

### 登录获取 Token
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

### 调用需要认证的接口
```bash
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

curl "http://localhost:8000/api/tickets/" \
  -H "Authorization: Bearer $TOKEN"
```

### 提交工单（无需认证）
```bash
curl -X POST "http://localhost:8000/api/tickets/" \
  -H "Content-Type: application/json" \
  -d '{"title":"邮件无法发送","description":"Outlook 提示 550 错误","contact":"user@example.com"}'
```

### 智能问答
```bash
curl -X POST "http://localhost:8000/api/chat/" \
  -H "Content-Type: application/json" \
  -d '{"query":"如何查看 Linux 磁盘使用情况？"}'
```
