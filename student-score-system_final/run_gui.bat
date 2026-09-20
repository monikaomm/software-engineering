@echo off
setlocal enabledelayedexpansion
title 学生成绩多维分析系统 - 启动器

rem ============================================================
rem  学生成绩多维分析系统 一键启动
rem ------------------------------------------------------------
rem  双击本文件即可（默认「静态模式」，只需要 Python）：
rem    1. 检查 / 修复后端 Python 环境（虚拟环境坏了会自动重建）
rem    2. 自检数据库（默认 SQLite：数据就是项目里的一个文件，
rem       不用装 MySQL，库和表会自动创建）
rem    3. 启动后端；前端页面由后端一起托管
rem    4. 自动打开浏览器 http://127.0.0.1:8000
rem
rem  需要先装好：Python 3.10 或更高版本。
rem
rem  可选参数：
rem    --dev           开发模式：额外用 Vite 起前端（需要 Node.js），
rem                    浏览器打开 http://localhost:5173
rem    --no-browser    只起服务，不打开浏览器
rem
rem  说明：本文件用 GBK(ANSI) 编码保存，并且不调用 chcp。
rem  因为 cmd 解析「UTF-8 + chcp 65001」的批处理时，
rem  遇到中文可能算错行边界，把半行当命令执行
rem  （报错形如 'xxx' 不是内部或外部命令），这是 Windows 自身的问题。
rem ============================================================

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

set "BACKEND=%ROOT%\backend"
set "FRONTEND=%ROOT%\frontend"
set "PY=%BACKEND%\venv\Scripts\python.exe"
set "REQ=%BACKEND%\requirements.txt"
set "DIST=%FRONTEND%\dist"

rem 国内镜像：没有梯子也能装依赖。
rem 依次尝试：清华 -> 阿里云 -> 官方源
set "PIP_MIRROR1=https://pypi.tuna.tsinghua.edu.cn/simple"
set "PIP_MIRROR2=https://mirrors.aliyun.com/pypi/simple/"
set "NPM_REGISTRY=https://registry.npmmirror.com"

set "DEV="
set "NOBROWSER="

for %%A in (%*) do (
  if /i "%%~A"=="--dev" set "DEV=1"
  if /i "%%~A"=="--no-browser" set "NOBROWSER=1"
)

set "PORT=8000"
set "URL=http://127.0.0.1:8000"
if defined DEV (
  set "PORT=5173"
  set "URL=http://localhost:5173"
)

echo ============================================================
echo   学生成绩多维分析系统
echo ============================================================
echo   项目目录： %ROOT%
if defined DEV (echo   启动模式： 开发模式（Vite + 后端）) else (echo   启动模式： 普通模式（后端一并托管页面）)
echo.


rem ---------- 0. 检查目录结构 ----------
if not exist "%BACKEND%\main.py" (
  echo [错误] 没找到 backend\main.py
  echo        请把 run_gui.bat 放在项目根目录（与 backend、frontend 同级）再运行。
  goto :fail
)

if not exist "%FRONTEND%\package.json" (
  echo [错误] 没找到 frontend\package.json，项目结构不完整。
  goto :fail
)

if not defined DEV (
  if not exist "%DIST%\index.html" (
    echo [错误] 没找到前端构建产物 frontend\dist\index.html。
    echo        正常下载下来的项目里是带着它的；如果确实没有，
    echo        请装好 Node.js 后执行： cd frontend 然后 npm install 然后 npm run build
    echo        或者用开发模式启动： run_gui.bat --dev
    goto :fail
  )
)


rem ---------- 1. 后端 Python 环境 ----------
rem 先试跑一下：虚拟环境是从别人机器拷过来时，python.exe 还在但已经不可用
rem （pyvenv.cfg 里记的是别人的解释器路径），这种情况要删掉重建。
set "VENV_OK="
if exist "%PY%" (
  "%PY%" -c "print(1)" >nul 2>nul
  if not errorlevel 1 set "VENV_OK=1"
)

if not defined VENV_OK (
  if exist "%BACKEND%\venv" (
    echo [1/3] 现有的虚拟环境不可用，正在重建 ...
    rmdir /s /q "%BACKEND%\venv"
  ) else (
    echo [1/3] 没找到后端虚拟环境，正在创建 ...
  )

  where python >nul 2>nul
  if errorlevel 1 (
    echo.
    echo [错误] 没找到 python 命令。
    echo        请先安装 Python 3.10 或更高版本： https://www.python.org/downloads/
    echo        安装时记得勾选 "Add Python to PATH"，装完重开本窗口。
    goto :fail
  )

  python -m venv "%BACKEND%\venv"
  if errorlevel 1 (
    echo [错误] 创建虚拟环境失败。
    goto :fail
  )
)

rem 依赖是否齐全
"%PY%" -c "import fastapi, uvicorn, sqlalchemy, pymysql, dotenv" >nul 2>nul

if errorlevel 1 (
  echo       正在安装后端依赖（首次需要联网，会用国内镜像，稍等）...
  if not exist "%REQ%" (
    echo [错误] 缺少 backend\requirements.txt，无法自动安装依赖。
    goto :fail
  )

  "%PY%" -m pip install --upgrade pip -i "%PIP_MIRROR1%" --timeout 60 --retries 3 >nul 2>nul

  set "PIP_OK="

  echo        下载源： 清华镜像
  "%PY%" -m pip install -r "%REQ%" -i "%PIP_MIRROR1%" --timeout 60 --retries 3
  if not errorlevel 1 set "PIP_OK=1"

  if not defined PIP_OK (
    echo        清华源没装上，换阿里云镜像再试 ...
    "%PY%" -m pip install -r "%REQ%" -i "%PIP_MIRROR2%" --timeout 60 --retries 3
    if not errorlevel 1 set "PIP_OK=1"
  )

  if not defined PIP_OK (
    echo        国内镜像没装上，换官方源再试（需要能访问 pypi.org）...
    "%PY%" -m pip install -r "%REQ%" --timeout 60 --retries 3
    if not errorlevel 1 set "PIP_OK=1"
  )

  if not defined PIP_OK (
    echo.
    echo [错误] 后端依赖安装失败。
    echo        如果上面的报错是超时 / 连接被重置，就是下载源连不上。
    echo        可以自己手动换个源重试（在本目录打开命令行）：
    echo          backend\venv\Scripts\python.exe -m pip install -r backend\requirements.txt -i %PIP_MIRROR1%
    echo        其它可用镜像：
    echo          -i https://mirrors.aliyun.com/pypi/simple/
    echo          -i https://mirrors.cloud.tencent.com/pypi/simple
    echo          -i https://mirrors.huaweicloud.com/repository/pypi/simple
    echo        也可以换个网络（手机热点）再试。
    goto :fail
  )
)
echo [1/3] 后端环境就绪。


rem ---------- 2. 数据库自检 ----------
echo [2/3] 检查数据库 ...
"%PY%" "%BACKEND%\init_db.py"
if errorlevel 1 (
  echo.
  echo [错误] 数据库自检没通过，请看上面的提示。
  goto :fail
)


rem ---------- 3. 启动服务 ----------
call :is_listening 8000
if errorlevel 1 (
  echo [3/3] 启动后端 ... （新窗口：成绩系统-后端）
  start "成绩系统-后端" /D "%BACKEND%" cmd /k ""%PY%" -m uvicorn main:app --host 127.0.0.1 --port 8000"
) else (
  echo [3/3] 后端已经在 8000 端口运行，跳过启动。
)

if defined DEV (
  if not exist "%FRONTEND%\node_modules" (
    echo       没找到前端依赖，正在 npm install（首次需要联网，稍等）...
    where npm >nul 2>nul
    if errorlevel 1 (
      echo [错误] 开发模式需要 Node.js（Vite 8 要求 20.19 或 22.12 以上）：
      echo        https://nodejs.org
      goto :fail
    )
    pushd "%FRONTEND%"
    call npm install --registry=%NPM_REGISTRY%
    if errorlevel 1 (
      echo        npm 镜像没装上，换官方源再试 ...
      call npm install
    )
    popd
  )

  call :is_listening 5173
  if errorlevel 1 (
    echo       启动前端开发服务器 ... （新窗口：成绩系统-前端）
    start "成绩系统-前端" /D "%FRONTEND%" cmd /k "npm run dev"
  ) else (
    echo       前端已经在 5173 端口运行，跳过启动。
  )
)


rem ---------- 4. 等端口就绪 ----------
echo       等待服务就绪 ...
set /a tries=0

:wait
call :is_listening %PORT%
if not errorlevel 1 goto :ready
set /a tries+=1
if !tries! geq 90 (
  echo.
  echo [错误] 等了 90 秒服务还没起来。
  echo        请看「成绩系统-后端」窗口里的报错信息。
  goto :fail
)
rem 用 ping 做等待，而不是 timeout：
rem timeout 在输入被重定向时会报错退出，ping 不受影响
ping -n 2 127.0.0.1 >nul
goto :wait

:ready
echo.
echo ============================================================
echo   启动完成
echo ============================================================
echo.
echo   页面地址： %URL%
echo   接口文档： http://127.0.0.1:8000/docs
echo.
echo   要停止系统：关闭「成绩系统-后端」窗口即可
if defined DEV echo              （开发模式还要关掉「成绩系统-前端」窗口）
echo   关闭本启动窗口不会停掉服务。
echo.

if defined NOBROWSER (
  echo （--no-browser：按要求没有打开浏览器）
  pause
  exit /b 0
)

start "" "%URL%"
echo 浏览器已打开。若没有自动跳转，请手动访问上面的页面地址。
echo.
pause
exit /b 0


:fail
echo.
echo 启动失败，请根据上面的提示处理后重试。
echo.
pause
exit /b 1


rem ============================================================
rem  子过程：检查某个端口是否已在监听
rem   用法： call :is_listening 8000
rem   返回： errorlevel 0 = 在监听，1 = 没在监听
rem ============================================================
:is_listening
netstat -an | findstr "LISTENING" | findstr /c:":%1 " >nul 2>nul
exit /b %errorlevel%
