cd $PSScriptRoot\..\backend
.\venv\Scripts\ruff.exe check app
.\venv\Scripts\pytest.exe -v
cd $PSScriptRoot\..\frontend
npm run lint
npm test
npm run build
