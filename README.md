# Construction Orders Tracker (Flask + SQLite)

Веб-додаток для обліку прийнятих замовлень на виконання будівельних робіт.

## Технології
- Python
- Flask
- SQLite
- Flask-SQLAlchemy
- HTML + Jinja2 + простий CSS

## Як запустити (коротко)

1. Встанови Python 3.10+
2. Розпакуй папку `construction_orders_app_final`
3. Відкрий цю папку у Visual Studio Code
4. Відкрий термінал у VS Code і виконай:

   ### Windows (PowerShell)

   ```powershell
   python -m venv .venv
   & .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python db_init.py
   python app.py
   ```

5. Відкрий у браузері: http://127.0.0.1:5000

Якщо щось зламається з базою, просто видали файл `instance/app.db` і ще раз виконай:
```powershell
python db_init.py
```