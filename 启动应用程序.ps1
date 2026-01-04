# 应用程序启动脚本 (PowerShell版本)
# 使用conda环境中的Python运行应用程序入口

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
# Python可执行文件路径（先尝试.conda\python.exe，如果不存在则尝试.conda\Scripts\python.exe）
$PythonExe = Join-Path $ScriptDir ".conda\python.exe"
if (-not (Test-Path $PythonExe)) {
    $PythonExe = Join-Path $ScriptDir ".conda\Scripts\python.exe"
}
$AppFile = Join-Path $ScriptDir "应用程序入口.py"

# 检查Python是否存在
if (-not (Test-Path $PythonExe)) {
    Write-Host "[错误] 找不到Python解释器" -ForegroundColor Red
    Write-Host "尝试的路径:" -ForegroundColor Yellow
    Write-Host "  1. $(Join-Path $ScriptDir '.conda\python.exe')" -ForegroundColor Yellow
    Write-Host "  2. $(Join-Path $ScriptDir '.conda\Scripts\python.exe')" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "请确保conda环境已正确安装" -ForegroundColor Yellow
    Read-Host "按Enter键退出"
    exit 1
}

# 检查应用程序文件是否存在
if (-not (Test-Path $AppFile)) {
    Write-Host "[错误] 找不到应用程序入口文件" -ForegroundColor Red
    Write-Host "路径: $AppFile" -ForegroundColor Yellow
    Read-Host "按Enter键退出"
    exit 1
}

# 运行应用程序
# 切换到脚本目录，确保相对路径正确
Set-Location $ScriptDir
Write-Host "正在启动应用程序..." -ForegroundColor Green
Write-Host "Python路径: $PythonExe" -ForegroundColor Cyan
Write-Host ""

& $PythonExe $AppFile

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "应用程序运行出错，退出码: $LASTEXITCODE" -ForegroundColor Red
    Read-Host "按Enter键退出"
}

