# 🚀 Easy Hosting Guide for dashboard.py

This guide covers the **easiest** hosting options for your Streamlit dashboard. All options are free or have free tiers.

---

## ⭐ **Option 1: Streamlit Community Cloud (RECOMMENDED - Easiest!)**

**Time Required:** 5-10 minutes  
**Cost:** FREE  
**Best For:** Streamlit apps specifically

### Steps:

1. **Push your code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

2. **Go to [share.streamlit.io](https://share.streamlit.io)**
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file path: `dashboard.py`
   - Click "Deploy"

3. **Set Environment Variables** (in Streamlit Cloud dashboard):
   - Go to your app settings
   - Click "Secrets" → "Edit secrets"
   - Add these:
     ```
     MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com
     MYSQL_USER=admin
     MYSQL_PASSWORD=Admin123
     MYSQL_DATABASE=bank_statement
     ```

4. **Done!** Your app will be live at `https://YOUR_APP_NAME.streamlit.app`

**Note:** Make sure your RDS database allows connections from Streamlit Cloud IPs (you may need to add `0.0.0.0/0` to security group temporarily, or use specific IPs).

---

## 🌐 **Option 2: Render (Free Tier Available)**

**Time Required:** 10-15 minutes  
**Cost:** FREE (with limitations)

### Steps:

1. **Push code to GitHub** (same as above)

2. **Go to [render.com](https://render.com)**
   - Sign up with GitHub
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

3. **Configure:**
   - **Name:** Your app name
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run dashboard.py --server.port=$PORT --server.address=0.0.0.0`
   - **Plan:** Free

4. **Set Environment Variables:**
   - Scroll down to "Environment Variables"
   - Add:
     - `MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com`
     - `MYSQL_USER=admin`
     - `MYSQL_PASSWORD=Admin123`
     - `MYSQL_DATABASE=bank_statement`

5. **Deploy!** Your app will be at `https://YOUR_APP_NAME.onrender.com`

---

## 🚂 **Option 3: Railway (Very Easy)**

**Time Required:** 10 minutes  
**Cost:** $5/month (free trial available)

### Steps:

1. **Go to [railway.app](https://railway.app)**
   - Sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"

2. **Select your repository**

3. **Railway auto-detects Streamlit**, but if not:
   - Go to Settings → Deploy
   - Set start command: `streamlit run dashboard.py --server.port=$PORT --server.address=0.0.0.0`

4. **Set Environment Variables:**
   - Go to Variables tab
   - Add all 4 MySQL variables

5. **Deploy!**

---

## 🔧 **Required Credentials/Environment Variables**

You need to set these **4 environment variables** in your hosting platform:

```
MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com
MYSQL_USER=admin
MYSQL_PASSWORD=Admin123
MYSQL_DATABASE=bank_statement
```

**⚠️ Security Note:** 
- For production, use strong passwords
- Consider using secrets management (AWS Secrets Manager, etc.)
- Never commit `.env` file to GitHub

---

## 📋 **Pre-Deployment Checklist**

- [ ] Code is pushed to GitHub
- [ ] `requirements.txt` is up to date
- [ ] `.env` file is NOT committed (add to `.gitignore`)
- [ ] Database security group allows connections from hosting platform
- [ ] Environment variables are set in hosting platform

---

## 🐛 **Common Issues & Solutions**

### Issue: "Can't connect to database"
**Solution:** 
- Check RDS security group allows inbound connections from `0.0.0.0/0` (or specific IPs)
- Verify environment variables are set correctly
- Check database is running

### Issue: "Module not found"
**Solution:** 
- Ensure all dependencies are in `requirements.txt`
- Check Python version compatibility

### Issue: "Port already in use"
**Solution:** 
- Use `$PORT` environment variable (already configured)

---

## 🎯 **Quick Comparison**

| Platform | Setup Time | Cost | Ease | Best For |
|----------|-----------|------|------|----------|
| **Streamlit Cloud** | 5 min | FREE | ⭐⭐⭐⭐⭐ | Streamlit apps |
| **Render** | 10 min | FREE* | ⭐⭐⭐⭐ | General web apps |
| **Railway** | 10 min | $5/mo | ⭐⭐⭐⭐ | Quick deployments |

*Render free tier spins down after inactivity

---

## 🚀 **Recommended: Streamlit Community Cloud**

**Why?** 
- Built specifically for Streamlit
- Zero configuration needed
- Free forever
- Automatic HTTPS
- Easy environment variable management

**Get started:** [share.streamlit.io](https://share.streamlit.io)

