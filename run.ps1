
param(
  [ValidateSet("test2","full")] [string]$Mode = "test2"
)
Write-Host "== Caminho da Vida v1.5 — Runner ==" -ForegroundColor Cyan
# Dependências mínimas
python -m pip install --upgrade pip
pip install requests
python run.py $Mode
