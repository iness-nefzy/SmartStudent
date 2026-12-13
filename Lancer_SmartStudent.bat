@echo off
title SmartStudent - Tableau de bord
cd /d "%~dp0"
echo.
echo Lancement de SmartStudent...
echo Laissez cette fenetre ouverte pendant l'utilisation.
echo.
where py >nul 2>&1
if not errorlevel 1 (
    py -3 app.py --open-browser
) else (
    where python >nul 2>&1
    if errorlevel 1 (
        echo Python est introuvable. Installez Python 3 depuis python.org.
        pause
        exit /b 1
    )
    python app.py --open-browser
)
echo.
echo SmartStudent est arrete.
pause
