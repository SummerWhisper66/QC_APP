@echo off
REM 应用程序启动脚本
REM 使用conda环境中的Python运行应用程序入口

setlocal

REM 获取脚本所在目录
set "SCRIPT_DIR=%~dp0"
set "PYTHON_EXE=%SCRIPT_DIR%.conda\python.exe"
set "APP_FILE=%SCRIPT_DIR%应用程序入口.py"

REM 检查Python是否存在
if not exist "%PYTHON_EXE%" (
    echo 错误: 找不到Python解释器
    echo 路径: %PYTHON_EXE%
    echo.
    echo 请确保conda环境已正确安装
    pause
    exit /b 1
)

REM 检查应用程序文件是否存在
if not exist "%APP_FILE%" (
    echo 错误: 找不到应用程序入口文件
    echo 路径: %APP_FILE%
    pause
    exit /b 1
)

REM 运行应用程序
echo 正在启动应用程序...
echo Python路径: %PYTHON_EXE%
echo.
"%PYTHON_EXE%" "%APP_FILE%"

if errorlevel 1 (
    echo.
    echo 应用程序运行出错，退出码: %errorlevel%
    pause
)

endlocal

