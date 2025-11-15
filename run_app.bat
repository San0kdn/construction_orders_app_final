@echo off
REM Простий скрипт для запуску застосунку у Windows

if not exist .venv (
    echo Створюємо віртуальне середовище...
    python -m venv .venv
)

call .venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py