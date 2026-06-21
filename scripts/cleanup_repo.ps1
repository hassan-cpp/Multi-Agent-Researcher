# Run this from the repository root to untrack committed venv/build files
# Usage (PowerShell):
#   ./scripts/cleanup_repo.ps1

Set-Location -Path "$PSScriptRoot/.."

if (-not (Test-Path .git)) {
    Write-Host ".git not found — initialize a git repo first or run these commands manually after cloning."
    Write-Host "Suggested commands:"
    Write-Host "  git init"
    Write-Host "  git add ."
    Write-Host "  git commit -m 'Initial commit'"
}

git add .gitignore
git rm -r --cached backend/.venv 2>$null || Write-Host 'backend/.venv not tracked'
git rm -r --cached frontend/dist 2>$null || Write-Host 'frontend/dist not tracked'
git rm --cached backend/.env 2>$null || Write-Host 'backend/.env not tracked'
git add backend/.env.example 2>$null
git commit -m "Cleanup: add .gitignore; untrack venv, build artifacts, and .env; add .env.example" || Write-Host 'Nothing to commit or git not initialized'
