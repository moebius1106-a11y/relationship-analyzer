# 啟動全中文男女關係互動分析輔助系統 (PowerShell) - 修正版
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "=== 🌿 男女關係互動分析輔助系統｜本機啟動器 ===" -ForegroundColor Cyan

# 1. 檢查 Python 環境
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ 找到 Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ 找不到 python 指令，請先安裝 Python 3.10 以上版本並加入系統 PATH。" -ForegroundColor Red
    exit 1
}

# 2. 直接安裝/更新相依套件 (最穩定的做法)
Write-Host "📦 正在檢查並安裝相依套件..." -ForegroundColor Yellow
python -m pip install -q -U streamlit pandas google-genai
Write-Host "✅ 套件安裝完成。" -ForegroundColor Green

# 3. 檢查 API 金鑰
if (-not $env:GEMINI_API_KEY) {
    Write-Host "💡 尚未設定 GEMINI_API_KEY 環境變數，目前將以「離線示範規則模式」啟動。" -ForegroundColor DarkYellow
} else {
    Write-Host "✅ 已偵測到 GEMINI_API_KEY，將啟用即時分析模式。" -ForegroundColor Green
}

# 4. 啟動 Streamlit
$targetApp = ".\app_zh_pro.py"
if (-not (Test-Path $targetApp)) {
    Write-Host "❌ 找不到 $targetApp，請確認腳本與主程式在同一資料夾。" -ForegroundColor Red
    exit 1
}

Write-Host "🚀 正在啟動 Streamlit 介面：$targetApp ..." -ForegroundColor Green
streamlit run $targetApp