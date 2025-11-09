# Script to clean git history and remove large files
# This will create a fresh commit without the large file history

Write-Host "Cleaning git history..." -ForegroundColor Yellow
Write-Host "This will remove .venv and large files from git history" -ForegroundColor Yellow
Write-Host ""

# Check if we're in a git repo
if (-Not (Test-Path ".git")) {
    Write-Host "Error: Not a git repository" -ForegroundColor Red
    exit 1
}

# Backup current branch
Write-Host "Creating backup branch..." -ForegroundColor Yellow
git branch backup-main 2>$null

# Remove .venv from all commits using filter-branch
Write-Host "Removing .venv from git history (this may take a while)..." -ForegroundColor Yellow
git filter-branch --force --index-filter "git rm -rf --cached --ignore-unmatch backend/.venv" --prune-empty --tag-name-filter cat -- --all

# Remove logs from history
Write-Host "Removing logs from git history..." -ForegroundColor Yellow
git filter-branch --force --index-filter "git rm -rf --cached --ignore-unmatch backend/logs/results.csv" --prune-empty --tag-name-filter cat -- --all

# Clean up
Write-Host "Cleaning up..." -ForegroundColor Yellow
git for-each-ref --format="delete %(refname)" refs/original | git update-ref --stdin
git reflog expire --expire=now --all
git gc --prune=now --aggressive

Write-Host ""
Write-Host "Git history cleaned!" -ForegroundColor Green
Write-Host "You can now try: git push -u origin main --force" -ForegroundColor Green
Write-Host ""
Write-Host "Note: If this doesn't work, you may need to create a fresh repository." -ForegroundColor Yellow

