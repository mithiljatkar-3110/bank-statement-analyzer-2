# Deployment Guide for dashboard.py

This guide covers the easiest ways to host your Streamlit dashboard application.

## 🚀 Option 1: Streamlit Community Cloud (EASIEST - Recommended)

**Time Required:** 5-10 minutes  
**Cost:** FREE  
**Best for:** Quick deployment, no server management

### Steps:

1. **Push your code to GitHub:**
   ```bash
   git add .
   git commit -m "Prepare for deployment"
   git push origin main
   ```

2. **Go to [share.streamlit.io](https://share.streamlit.io)**
   - Sign in with GitHub
   - Click "New app"
   - Select your repository and branch
   - Set Main file path: `dashboard.py`
   - Click "Deploy"

3. **Set Environment Variables:**
   - In the Streamlit Cloud dashboard, go to "Settings" → "Secrets"
   - Add these secrets:
     ```
     MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com
     MYSQL_USER=admin
     MYSQL_PASSWORD=Admin123
     MYSQL_DATABASE=bank_statement
     ```

4. **Redeploy** - Your app will automatically redeploy with the new secrets

### Credentials Required:
- ✅ GitHub account (free)
- ✅ Database credentials (already have them)

---

## 🌐 Option 2: Render (Alternative)

**Time Required:** 10-15 minutes  
**Cost:** FREE tier available  
**Best for:** More control, similar to Heroku

### Steps:

1. **Create account at [render.com](https://render.com)**

2. **Create a new Web Service:**
   - Connect your GitHub repository
   - Choose "Web Service"
   - Build command: `pip install -r requirements.txt`
   - Start command: `streamlit run dashboard.py --server.port=$PORT --server.address=0.0.0.0`

3. **Set Environment Variables:**
   - In Render dashboard → Environment
   - Add:
     - `MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com`
     - `MYSQL_USER=admin`
     - `MYSQL_PASSWORD=Admin123`
     - `MYSQL_DATABASE=bank_statement`

### Credentials Required:
- ✅ Render account (free)
- ✅ Database credentials (already have them)

---

## 🚂 Option 3: Railway

**Time Required:** 10-15 minutes  
**Cost:** $5/month (free trial available)  
**Best for:** Modern platform, easy scaling

### Steps:

1. **Create account at [railway.app](https://railway.app)**

2. **Create new project from GitHub**

3. **Add environment variables** in Railway dashboard:
   - `MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com`
   - `MYSQL_USER=admin`
   - `MYSQL_PASSWORD=Admin123`
   - `MYSQL_DATABASE=bank_statement`

4. **Set start command:** `streamlit run dashboard.py --server.port=$PORT`

### Credentials Required:
- ✅ Railway account (free trial)
- ✅ Database credentials (already have them)

---

## 📋 Required Credentials Summary

You need to provide these **environment variables** (secrets) on any platform:

| Variable | Value |
|----------|-------|
| `MYSQL_HOST` | `bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com` |
| `MYSQL_USER` | `admin` |
| `MYSQL_PASSWORD` | `Admin123` |
| `MYSQL_DATABASE` | `bank_statement` |

**⚠️ Important:** Make sure your AWS RDS database allows connections from the hosting platform's IP addresses. You may need to:
- Update RDS security group to allow inbound connections from the hosting platform
- Or set RDS to be publicly accessible (if not already)

---

## 🔒 Security Note

The current setup uses environment variables, which is good. However, for production:
- Consider using AWS Secrets Manager or similar
- Use stronger database passwords
- Enable SSL/TLS for database connections

---

## ✅ Quick Start (Streamlit Community Cloud)

**Fastest way to deploy:**

1. Push code to GitHub
2. Go to https://share.streamlit.io
3. Deploy with secrets configured
4. Done! 🎉

Your app will be live at: `https://your-app-name.streamlit.app`

