# Fix "Python was not found" on Windows

## What’s wrong
Windows is using the **Microsoft Store** stub for `python` instead of your installed Python. Your real Python is at:
`C:\Users\rames\AppData\Local\Programs\Python\Python313\`

## Option 1: Use the `py` launcher (quick fix)
Use `py` instead of `python` in this project:

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
py -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Option 2: Disable the Store alias (fix `python` globally)
1. Press **Win + I** → **Apps** → **Advanced app settings** → **App execution aliases**.
2. Turn **OFF** the toggles for:
   - **python.exe** (App Installer)
   - **python3.exe** (App Installer)
3. Close and reopen your terminal. `python` should now use your installed Python.

## Option 3: Use full path in this project
```powershell
& "C:\Users\rames\AppData\Local\Programs\Python\Python313\python.exe" -m venv venv
```

Recommendation: use **Option 1** for this repo and **Option 2** so `python` works everywhere.
