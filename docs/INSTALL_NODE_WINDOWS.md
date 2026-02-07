# Install Node.js (npm) on Windows

The frontend needs **Node.js** (which includes **npm**). If you see `'npm' is not recognized`, install Node.js first.

## Option 1: Official installer (recommended)

1. Go to **https://nodejs.org**
2. Download the **LTS** version (e.g. "20.x LTS").
3. Run the installer (.msi).
4. Ensure **"Add to PATH"** is checked, then finish the setup.
5. **Close and reopen** your terminal (or Cursor).
6. Verify:
   ```powershell
   node --version
   npm --version
   ```

## Option 2: Winget

```powershell
winget install OpenJS.NodeJS.LTS
```

Then close and reopen the terminal.

## Option 3: Chocolatey

If you use Chocolatey:

```powershell
choco install nodejs-lts
```

---

After installation, from the project root:

```powershell
cd frontend
npm install
npm run dev
```

Then open http://localhost:3000 in your browser.
