# 应用程序启动脚本 (PowerShell版本)
# 使用conda环境中的Python运行应用程序入口

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $ScriptDir ".conda\python.exe"
$AppFile = Join-Path $ScriptDir "应用程序入口.py"

# 检查Python是否存在
if (-not (Test-Path $PythonExe)) {
    Write-Host "错误: 找不到Python解释器" -ForegroundColor Red
    Write-Host "路径: $PythonExe" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "请确保conda环境已正确安装" -ForegroundColor Yellow
    Read-Host "按Enter键退出"
    exit 1
}

# 检查应用程序文件是否存在
if (-not (Test-Path $AppFile)) {
    Write-Host "错误: 找不到应用程序入口文件" -ForegroundColor Red
    Write-Host "路径: $AppFile" -ForegroundColor Yellow
    Read-Host "按Enter键退出"
    exit 1
}

# 运行应用程序
Write-Host "正在启动应用程序..." -ForegroundColor Green
Write-Host "Python路径: $PythonExe" -ForegroundColor Cyan
Write-Host ""

& $PythonExe $AppFile

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "应用程序运行出错，退出码: $LASTEXITCODE" -ForegroundColor Red
    Read-Host "按Enter键退出"
}

