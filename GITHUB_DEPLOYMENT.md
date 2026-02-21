# GitHub Deployment Guide

This guide will help you push the ACC to Braze Migration Tool to your GitHub repository.

## Repository Information
- **Repository URL**: https://github.com/sam-19900/acc_content_converter
- **Branch**: main

## Quick Push (Recommended)

### Option 1: Using GitHub CLI (Easiest)
```bash
# Install GitHub CLI if not already installed
# Visit: https://cli.github.com/

# Authenticate
gh auth login

# Push to GitHub
cd /app
git push -u origin main
```

### Option 2: Using Personal Access Token
```bash
# 1. Create a Personal Access Token:
#    - Go to: https://github.com/settings/tokens
#    - Click "Generate new token (classic)"
#    - Select scopes: repo (all)
#    - Generate and copy the token

# 2. Push with token
cd /app
git remote set-url origin https://YOUR_TOKEN@github.com/sam-19900/acc_content_converter.git
git push -u origin main

# 3. After pushing, remove token from URL for security
git remote set-url origin https://github.com/sam-19900/acc_content_converter.git
```

### Option 3: Using SSH (Most Secure)
```bash
# 1. Generate SSH key if you don't have one
ssh-keygen -t ed25519 -C "your_email@example.com"

# 2. Add SSH key to GitHub
#    - Copy your public key: cat ~/.ssh/id_ed25519.pub
#    - Go to: https://github.com/settings/keys
#    - Click "New SSH key" and paste

# 3. Change remote to SSH
cd /app
git remote set-url origin git@github.com:sam-19900/acc_content_converter.git
git push -u origin main
```

## What Will Be Pushed

The following features and files will be committed:

### Core Application
- ✅ Full-stack ACC to Braze migration tool
- ✅ Intelligent scriptlet converter (ACC → LIQUID)
- ✅ React frontend with Swiss design system
- ✅ FastAPI backend with MongoDB
- ✅ Batch job scheduling with APScheduler
- ✅ Email notifications via Resend

### Azure Functions
- ✅ Serverless conversion endpoints
- ✅ Automated deployment script
- ✅ Function configuration files

### Documentation
- ✅ Comprehensive README.md
- ✅ BATCH_SCHEDULING.md (batch jobs guide)
- ✅ Azure Functions deployment docs
- ✅ API documentation

### Configuration
- ✅ requirements.txt (Python dependencies)
- ✅ package.json (Node dependencies)
- ✅ .gitignore (excluding sensitive files)

## Verify Push Success

After pushing, verify your repository:

```bash
# Check remote repository
git remote -v

# View commit history
git log --oneline -10

# Verify files on GitHub
# Visit: https://github.com/sam-19900/acc_content_converter
```

## Post-Push Setup

After pushing to GitHub, update your repository settings:

1. **Add Repository Description**:
   - ACC to Braze migration tool with batch scheduling and Azure Functions

2. **Add Topics/Tags**:
   - adobe-campaign-classic
   - braze
   - migration-tool
   - azure-functions
   - batch-processing
   - email-notifications
   - react
   - fastapi
   - mongodb

3. **Enable GitHub Pages** (optional):
   - Settings → Pages
   - Deploy from main branch /docs folder
   - Or deploy frontend build

4. **Add Secrets** (for CI/CD):
   - Settings → Secrets → Actions
   - Add: RESEND_API_KEY, MONGO_URL, etc.

## Troubleshooting

### Error: "Authentication failed"
- Ensure your GitHub token has correct permissions
- Token must have `repo` scope
- Check token hasn't expired

### Error: "Permission denied (publickey)"
- Add your SSH key to GitHub
- Check SSH agent: `ssh-add -l`
- Test connection: `ssh -T git@github.com`

### Error: "Remote already exists"
- Remove and re-add: `git remote remove origin`
- Then: `git remote add origin <URL>`

### Force Push (if needed)
```bash
# ⚠️ Warning: This will overwrite remote history
git push -f origin main
```

## Next Steps After Push

1. **Clone on Another Machine**:
   ```bash
   git clone https://github.com/sam-19900/acc_content_converter.git
   cd acc_content_converter
   ```

2. **Install Dependencies**:
   ```bash
   # Backend
   cd backend
   pip install -r requirements.txt
   
   # Frontend
   cd frontend
   yarn install
   ```

3. **Configure Environment**:
   - Copy `.env.example` files
   - Add your API keys
   - Configure MongoDB connection

4. **Deploy to Production**:
   - Follow Azure Functions deployment guide
   - Set up CI/CD pipeline (GitHub Actions)
   - Configure environment variables

## Support

For issues:
- Check GitHub Issues: https://github.com/sam-19900/acc_content_converter/issues
- Review documentation in `/app/README.md`
- Check deployment logs

---

**Repository**: https://github.com/sam-19900/acc_content_converter
**Last Updated**: $(date)
