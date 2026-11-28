@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Bingo - Criador de NPCs
where python >nul 2>nul
if errorlevel 1 goto try_py
python -X utf8 -m criador.server
goto done
:try_py
where py >nul 2>nul
if errorlevel 1 goto missing
py -3 -X utf8 -m criador.server
goto done
:missing
echo Python 3.10 ou superior nao encontrado. Instale Python em python.org e tente novamente.
:done
if errorlevel 1 pause
endlocal
