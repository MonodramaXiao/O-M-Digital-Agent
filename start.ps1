# 一键启动运维数字员工系统（Windows）
# 使用方法：在项目根目录 ops-digital-employee\ 下运行此脚本
# PowerShell 执行策略如受限，请先运行：
#   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

# 统一控制台编码为 UTF-8，避免中文日志乱码
try {
    chcp 65001 > $null
    [Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    $OutputEncoding = [Console]::OutputEncoding
} catch {
    Write-Host "[提示] 控制台编码切换失败，可能出现中文乱码" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   Starting Ops Digital Employee             " -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# ── 1. 启动 Ollama ─────────────────────────────────────
$OllamaPath = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
$OllamaRunning = Get-Process -Name "ollama" -ErrorAction SilentlyContinue

if (-not (Test-Path $OllamaPath)) {
    Write-Host "[WARN] Ollama not found. Install first: https://ollama.com/download" -ForegroundColor Red
} elseif ($OllamaRunning) {
    Write-Host "[1/3] Ollama is already running." -ForegroundColor Green
} else {
    Write-Host "[1/3] Starting Ollama service..." -ForegroundColor Yellow
    Start-Process -FilePath $OllamaPath -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    Write-Host "[1/3] Ollama started." -ForegroundColor Green
}

# ── 2. 启动后端 ────────────────────────────────────────
$BackendDir = Join-Path $ProjectRoot "backend"
$VenvActivate = Join-Path $BackendDir "venv\Scripts\Activate.ps1"

if (-not (Test-Path $VenvActivate)) {
    Write-Host "[ERROR] Backend virtual environment not found. Run:" -ForegroundColor Red
    Write-Host "  cd backend" -ForegroundColor Yellow
    Write-Host "  python -m venv venv" -ForegroundColor Yellow
    Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
    Write-Host "  pip install -r requirements.txt" -ForegroundColor Yellow
    exit 1
}

Write-Host "[2/3] Starting backend (http://localhost:8000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "chcp 65001; Set-Location '$BackendDir'; .\venv\Scripts\Activate.ps1; Write-Host 'Backend is starting...' -ForegroundColor Cyan; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
)
Write-Host "[2/3] Backend terminal opened. First run may take 1-3 minutes." -ForegroundColor Yellow
Start-Sleep -Seconds 8

# ── 3. 启动前端 ────────────────────────────────────────
$FrontendDir = Join-Path $ProjectRoot "frontend"
$NodeModules = Join-Path $FrontendDir "node_modules"

if (-not (Test-Path $NodeModules)) {
    Write-Host "[ERROR] Frontend dependencies not found. Run:" -ForegroundColor Red
    Write-Host "  cd frontend" -ForegroundColor Yellow
    Write-Host "  npm install" -ForegroundColor Yellow
    exit 1
}

Write-Host "[3/3] Starting frontend (http://localhost:5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "chcp 65001; Set-Location '$FrontendDir'; Write-Host 'Frontend is starting...' -ForegroundColor Cyan; npm run dev"
)

# ── 完成 ──────────────────────────────────────────────
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "   All services started                     " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "  Backend : http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Default account: admin / admin123" -ForegroundColor Yellow
Write-Host ""
Write-Host "  To stop: close the backend/frontend PowerShell windows" -ForegroundColor Gray
Write-Host ""
