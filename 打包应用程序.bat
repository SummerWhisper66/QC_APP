@echo off
chcp 65001 >nul
REM 应用程序打包脚本 - 使用PyInstaller打包为exe文件
REM Application Packaging Script - Build exe using PyInstaller

setlocal

echo ========================================
echo 应用程序打包脚本
echo ========================================
echo.

REM 获取脚本所在目录
set "SCRIPT_DIR=%~dp0"
REM Python可执行文件路径（先尝试.conda\python.exe，如果不存在则尝试.conda\Scripts\python.exe）
set "PYTHON_EXE=%SCRIPT_DIR%.conda\python.exe"
if not exist "%PYTHON_EXE%" (
    set "PYTHON_EXE=%SCRIPT_DIR%.conda\Scripts\python.exe"
)
set "SPEC_FILE=%SCRIPT_DIR%build_exe.spec"

REM 检查Python是否存在
if not exist "%PYTHON_EXE%" (
    echo [错误] 找不到Python解释器
    echo 路径: %PYTHON_EXE%
    echo.
    echo 请确保conda环境已正确安装
    pause
    exit /b 1
)

REM 检查spec文件是否存在
if not exist "%SPEC_FILE%" (
    echo [错误] 找不到打包配置文件
    echo 路径: %SPEC_FILE%
    pause
    exit /b 1
)

echo [1/3] 检查PyInstaller是否已安装...
"%PYTHON_EXE%" -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [信息] PyInstaller未安装，正在安装...
    "%PYTHON_EXE%" -m pip install pyinstaller
    if errorlevel 1 (
        echo [错误] PyInstaller安装失败
        pause
        exit /b 1
    )
    echo [成功] PyInstaller安装完成
) else (
    echo [成功] PyInstaller已安装
)
echo.

echo [2/3] 清理之前的构建文件...
REM 切换到脚本目录，确保清理正确的目录
cd /d "%SCRIPT_DIR%"
if exist "build" (
    rmdir /s /q "build"
    echo [信息] 已删除build目录
)
if exist "dist" (
    rmdir /s /q "dist"
    echo [信息] 已删除dist目录
)
echo.

echo [3/3] 开始打包应用程序...
echo 这可能需要几分钟时间，请耐心等待...
echo 注意：spec文件中已配置自动收集PyQt5文件
echo 如果遇到Qt插件路径错误，这是PyInstaller处理中文路径的已知问题
echo 建议将项目移动到不包含中文的路径，或使用英文路径创建conda环境
echo.
REM 使用spec文件打包（spec文件中已配置收集PyQt5）
REM 确保在脚本目录下执行打包命令
cd /d "%SCRIPT_DIR%"
"%PYTHON_EXE%" -m PyInstaller "%SPEC_FILE%" --clean --noconfirm

if errorlevel 1 (
    echo.
    echo [错误] 打包失败，请检查错误信息
    pause
    exit /b 1
)

echo.
echo ========================================
echo 打包完成！
echo ========================================
echo.
echo 可执行文件位置: dist\应用程序启动器.exe
echo.
echo 提示：
echo - 如果打包的exe文件无法运行，请检查是否有缺失的依赖
echo - 可以在命令行运行exe查看详细错误信息
echo - 建议在干净的Windows系统上测试exe文件
echo.
pause

endlocal

