# Push to GitHub - Instructions

## Issue: Large Files in Git History

The `.venv` folder (virtual environment) was accidentally committed to git, and it contains large files that exceed GitHub's 100MB limit. We need to remove these from git history.

## Solution Options

### Option 1: Clean Git History (Recommended if repository is new)

Run the cleanup script:

```powershell
.\clean_git_history.ps1
```

Then push:
```powershell
git push -u origin main --force
```

### Option 2: Fresh Start (Recommended if repository is empty or new)

If the GitHub repository is empty or you don't mind losing commit history:

```powershell
# 1. Remove git history
Remove-Item -Recurse -Force .git

# 2. Initialize fresh repository
git init
git add .
git commit -m "Initial commit: CyberGuard AI project"

# 3. Add remote
git remote add origin https://github.com/Ravi707070/CyberGaurd_AI.git

# 4. Push
git push -u origin main --force
```

### Option 3: Manual Clean (If you want to keep some history)

```powershell
# 1. Create a new orphan branch (no history)
git checkout --orphan clean-main

# 2. Add all files (respects .gitignore)
git add .

# 3. Commit
git commit -m "Initial commit: CyberGuard AI - Clean version"

# 4. Delete old main branch
git branch -D main

# 5. Rename current branch to main
git branch -m main

# 6. Force push
git push -u origin main --force
```

## Verification

After pushing, verify the repository doesn't contain large files:

```powershell
# Check repository size
git count-objects -vH

# Verify .venv is not tracked
git ls-files | Select-String "\.venv"
```

## Important Notes

1. **.gitignore is configured** - The `.gitignore` file will prevent `.venv`, logs, and cache files from being added in the future.

2. **Virtual Environment** - Users will need to create their own virtual environment:
   ```powershell
   cd backend
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Logs** - Log files are excluded and won't be pushed to GitHub.

4. **Models** - Model files downloaded from Hugging Face are cached locally and won't be in the repository (they're downloaded on first use).

## After Pushing

Once successfully pushed:
- Repository will only contain source code
- No virtual environment files
- No log files
- No large model files
- Clean and ready for collaboration

## Troubleshooting

If you still get errors about large files:

1. Check if repository exists on GitHub
2. Make sure you have write access
3. Try Option 2 (Fresh Start) - it's the most reliable
4. Contact GitHub support if repository has important history to preserve

