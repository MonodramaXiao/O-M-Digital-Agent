#!/bin/bash
# 一键启动运维数字员工系统（Linux / macOS）
# 使用方法：
#   chmod +x start.sh
#   ./start.sh

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

echo ""
echo "============================================"
echo "   启动 运维数字员工系统"
echo "============================================"
echo ""

# ── 1. 检查并启动 Ollama ─────────────────────────────
if ! command -v ollama &> /dev/null; then
    echo "[警告] 未找到 ollama 命令，请先安装："
    echo "  curl -fsSL https://ollama.com/install.sh | sh"
    echo ""
else
    if pgrep -x "ollama" > /dev/null; then
        echo "[1/3] Ollama 已在运行 ✓"
    else
        echo "[1/3] 启动 Ollama 服务..."
        ollama serve > /tmp/ops-ollama.log 2>&1 &
        sleep 3
        echo "[1/3] Ollama 启动完成 ✓ (日志：/tmp/ops-ollama.log)"
    fi
fi

# ── 2. 启动后端 ───────────────────────────────────────
if [ ! -f "$BACKEND_DIR/venv/bin/activate" ]; then
    echo "[错误] 后端虚拟环境不存在，请先执行："
    echo "  cd backend"
    echo "  python3.11 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

echo "[2/3] 启动后端服务 (http://localhost:8000)..."
cd "$BACKEND_DIR"
source venv/bin/activate
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/ops-backend.log 2>&1 &
BACKEND_PID=$!
echo "[2/3] 后端已启动（PID: $BACKEND_PID，日志：/tmp/ops-backend.log）"
echo "      首次启动会下载嵌入模型，请稍候..."
sleep 6

# ── 3. 启动前端 ───────────────────────────────────────
if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
    echo "[错误] 前端依赖未安装，请先执行："
    echo "  cd frontend"
    echo "  npm install"
    exit 1
fi

echo "[3/3] 启动前端服务 (http://localhost:5173)..."
cd "$FRONTEND_DIR"
nohup npm run dev > /tmp/ops-frontend.log 2>&1 &
FRONTEND_PID=$!
echo "[3/3] 前端已启动（PID: $FRONTEND_PID，日志：/tmp/ops-frontend.log）"

# ── 完成 ──────────────────────────────────────────────
echo ""
echo "============================================"
echo "   所有服务已启动！"
echo "============================================"
echo ""
echo "  前端界面：http://localhost:5173"
echo "  后端 API：http://localhost:8000"
echo "  API 文档：http://localhost:8000/docs"
echo ""
echo "  默认账号：admin / admin123"
echo ""
echo "  实时查看日志："
echo "    后端：tail -f /tmp/ops-backend.log"
echo "    前端：tail -f /tmp/ops-frontend.log"
echo ""
echo "  停止所有服务："
echo "    kill $BACKEND_PID $FRONTEND_PID"
echo ""
