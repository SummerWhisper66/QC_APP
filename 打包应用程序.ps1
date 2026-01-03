# 应用程序打包脚本 (PowerShell版本)
# Application Packaging Script (PowerShell Version)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "应用程序打包脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
# Python可执行文件路径（先尝试.conda\python.exe，如果不存在则尝试.conda\Scripts\python.exe）
$PythonExe = Join-Path $ScriptDir ".conda\python.exe"
if (-not (Test-Path $PythonExe)) {
    $PythonExe = Join-Path $ScriptDir ".conda\Scripts\python.exe"
}
$SpecFile = Join-Path $ScriptDir "build_exe.spec"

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

# 检查spec文件是否存在
if (-not (Test-Path $SpecFile)) {
    Write-Host "[错误] 找不到打包配置文件" -ForegroundColor Red
    Write-Host "路径: $SpecFile" -ForegroundColor Yellow
    Read-Host "按Enter键退出"
    exit 1
}

Write-Host "[1/3] 检查PyInstaller是否已安装..." -ForegroundColor Green
$pipShow = & $PythonExe -m pip show pyinstaller 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[信息] PyInstaller未安装，正在安装..." -ForegroundColor Yellow
    & $PythonExe -m pip install pyinstaller
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] PyInstaller安装失败" -ForegroundColor Red
        Read-Host "按Enter键退出"
        exit 1
    }
    Write-Host "[成功] PyInstaller安装完成" -ForegroundColor Green
} else {
    Write-Host "[成功] PyInstaller已安装" -ForegroundColor Green
}
Write-Host ""

Write-Host "[2/3] 清理之前的构建文件..." -ForegroundColor Green
if (Test-Path "build") {
    Remove-Item -Path "build" -Recurse -Force
    Write-Host "[信息] 已删除build目录" -ForegroundColor Yellow
}
if (Test-Path "dist") {
    Remove-Item -Path "dist" -Recurse -Force
    Write-Host "[信息] 已删除dist目录" -ForegroundColor Yellow
}
Write-Host ""

Write-Host "[3/3] 开始打包应用程序..." -ForegroundColor Green
Write-Host "这可能需要几分钟时间，请耐心等待..." -ForegroundColor Yellow
Write-Host "注意：spec文件中已配置自动收集PyQt5文件，避免中文路径问题" -ForegroundColor Cyan
Write-Host ""

# 使用spec文件打包（spec文件中已配置收集PyQt5）
& $PythonExe -m PyInstaller $SpecFile --clean --noconfirm

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[错误] 打包失败，请检查错误信息" -ForegroundColor Red
    Read-Host "按Enter键退出"
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "打包完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "可执行文件位置: dist\应用程序启动器.exe" -ForegroundColor Cyan
Write-Host ""
Write-Host "提示：" -ForegroundColor Yellow
Write-Host "- 如果打包的exe文件无法运行，请检查是否有缺失的依赖" -ForegroundColor White
Write-Host "- 可以在命令行运行exe查看详细错误信息" -ForegroundColor White
Write-Host "- 建议在干净的Windows系统上测试exe文件" -ForegroundColor White
Write-Host ""
Read-Host "按Enter键退出"

