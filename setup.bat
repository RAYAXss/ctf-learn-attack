@echo off
REM Installation complete de CHRONOS (premiere fois uniquement). Clone CTFd 3.8.9,
REM cree un venv Python dedie, installe les dependances, puis seed la plateforme.
chcp 65001 >nul
title CHRONOS - Installation
cd /d "%~dp0"

where git >nul 2>nul
if errorlevel 1 (
  echo Git est requis (https://git-scm.com/) et n'a pas ete trouve dans le PATH.
  pause
  exit /b 1
)

where python >nul 2>nul
if errorlevel 1 (
  echo Python est requis (https://www.python.org/) et n'a pas ete trouve dans le PATH.
  pause
  exit /b 1
)

if exist "ctfd\CTFd" (
  echo ctfd\ existe deja, on ne reclone pas. Supprime le dossier "ctfd" pour repartir a zero.
) else (
  echo Clonage de CTFd 3.8.9...
  git clone --depth 1 --branch 3.8.9 https://github.com/CTFd/CTFd.git ctfd
  if errorlevel 1 (
    echo Echec du clonage de CTFd.
    pause
    exit /b 1
  )
)

echo Creation de l'environnement Python (ctfd\.venv)...
python -m venv ctfd\.venv
if errorlevel 1 (
  echo Echec de la creation du venv.
  pause
  exit /b 1
)

echo Installation des dependances (peut prendre quelques minutes)...
ctfd\.venv\Scripts\python -m pip install --upgrade pip
ctfd\.venv\Scripts\python -m pip install -r req-win.txt
if errorlevel 1 (
  echo Echec de l'installation des dependances.
  pause
  exit /b 1
)

echo Initialisation de CHRONOS (comptes, quetes, theme)...
ctfd\.venv\Scripts\python seed_ctfd.py
if errorlevel 1 (
  echo Echec de l'initialisation.
  pause
  exit /b 1
)

echo.
echo Installation terminee. Lance start.bat pour demarrer CHRONOS.
pause
