@echo off
cd /d "%~dp0"
set DATABASE_URL=sqlite:///./dev_preview.db
set JWT_SECRET_KEY=local-dev-preview-secret-key-change-in-production-32chars
set RATE_LIMIT_ENABLED=false
echo === Migration et seed de dev_preview.db ===
".venv\Scripts\alembic.exe" upgrade head
".venv\Scripts\python.exe" -m app.db.seed
echo.
echo === Demarrage DZ-StageTrack API sur http://127.0.0.1:8000 ===
echo Swagger UI : http://127.0.0.1:8000/docs
echo Health     : http://127.0.0.1:8000/health
".venv\Scripts\uvicorn.exe" app.main:app --host 127.0.0.1 --port 8000 --reload
pause
