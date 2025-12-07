# 🚀 Quick Deploy to Render.com

## Prerequisites
- GitHub account
- Render.com account (free tier works!)
- Your code pushed to GitHub

---

## 📋 Deployment Steps (5 Minutes)

### Step 1: Push Code to GitHub

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Bank Statement Converter"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

---

### Step 2: Create Web Service on Render

1. **Go to Render Dashboard**
   - Visit: https://dashboard.render.com
   - Click **"New +"** button (top right)
   - Select **"Web Service"**

2. **Connect GitHub Repository**
   - Click **"Connect account"** if first time
   - Authorize Render to access your GitHub
   - Find and select your repository
   - Click **"Connect"**

---

### Step 3: Configure Web Service

Fill in these settings:

| Setting | Value |
|---------|-------|
| **Name** | `bank-statement-converter` (or your choice) |
| **Region** | Choose closest to you |
| **Branch** | `main` |
| **Root Directory** | Leave blank |
| **Environment** | **Docker** ✅ |
| **Plan** | Free |

**Important:** Make sure **Environment** is set to **Docker**!

---

### Step 4: Advanced Settings (Optional)

Click **"Advanced"** and add:

| Environment Variable | Value |
|---------------------|-------|
| `PORT` | `8000` |

(Render automatically sets PORT, but you can override)

---

### Step 5: Deploy!

1. Click **"Create Web Service"**
2. Render will:
   - ✅ Detect your Dockerfile
   - ✅ Build Docker image (includes Java for tabula-py)
   - ✅ Deploy your app
   - ✅ Assign a public URL

**Build time:** ~5-10 minutes (first deploy)

---

## 🎉 Your App is Live!

Once deployed, you'll get a URL like:
```
https://bank-statement-converter.onrender.com
```

**Test it:**
- Visit the URL to see the upload interface
- Upload a PDF and convert!

---

## 🔍 Monitor Your Deployment

### View Logs
- Go to your service dashboard
- Click **"Logs"** tab
- See real-time application logs

### Health Check
```bash
curl https://YOUR_APP_URL.onrender.com/health
```

Expected response:
```json
{
  "status": "healthy",
  "message": "Bank Statement Converter API is running"
}
```

---

## 📱 Access Your App

### Web Interface
```
https://YOUR_APP_URL.onrender.com
```

### API Endpoint
```bash
curl -X POST "https://YOUR_APP_URL.onrender.com/convert?bank=axis" \
     -F "file=@statement.pdf" \
     --output converted.csv
```

### API Documentation
- Swagger: `https://YOUR_APP_URL.onrender.com/docs`
- ReDoc: `https://YOUR_APP_URL.onrender.com/redoc`

---

## ⚡ Why Docker on Render?

✅ **Auto-detects Dockerfile** - No manual configuration  
✅ **Java included** - tabula-py works out of the box  
✅ **Fast builds** - Cached layers  
✅ **Zero config** - Just works!  

---

## 🔄 Update Your App

Every time you push to GitHub:

```bash
git add .
git commit -m "Update feature"
git push origin main
```

Render **automatically rebuilds and redeploys**! 🚀

---

## 💰 Render Free Tier

**Includes:**
- ✅ 750 hours/month
- ✅ Auto-deploy on push
- ✅ SSL certificate (HTTPS)
- ✅ Custom domain support
- ⚠️ Spins down after 15 min inactivity
- ⚠️ Cold starts (~30 seconds)

**Paid tiers:** No spin-down, faster, more resources

---

## 🐛 Troubleshooting

### Build Failed?

**Check logs in Render dashboard:**

1. **Missing dependencies?**
   - Verify `requirements.txt` is in root
   - Check Dockerfile copies it correctly

2. **Java not found?**
   - Should work (Dockerfile installs it)
   - Check build logs

3. **Port issues?**
   - Render sets PORT automatically
   - `run.py` uses `os.environ.get("PORT", 8000)`

### App Not Responding?

1. **Check Health Status**
   - Dashboard shows "Live" or "Failed"
   - View logs for errors

2. **Cold Start**
   - Free tier sleeps after inactivity
   - First request takes ~30 seconds

3. **Memory Issues**
   - Free tier: 512MB RAM
   - Large PDFs might timeout
   - Consider paid tier

---

## 🎯 Quick Deploy Checklist

- [ ] Code pushed to GitHub
- [ ] Dockerfile in root directory
- [ ] requirements.txt in root directory
- [ ] app/ folder with all code
- [ ] run.py in root directory
- [ ] Connected GitHub to Render
- [ ] Selected "Docker" environment
- [ ] Clicked "Create Web Service"
- [ ] Waited for build to complete
- [ ] Tested the live URL

---

## 📊 Expected Build Process

```
1. Cloning repository...                    ✅
2. Analyzing Dockerfile...                  ✅
3. Building Docker image...                 ✅
   - Installing system packages (Java)      ✅
   - Installing Python dependencies         ✅
   - Copying application code              ✅
4. Starting application...                  ✅
5. Health check passed                      ✅
6. Deployment successful!                   🎉
```

---

## 🔐 Security Notes

### Environment Variables (if needed)

Add in Render dashboard:
- Go to service → Environment
- Add any sensitive config
- Don't commit secrets to GitHub!

### Custom Domain

1. Go to service → Settings
2. Add custom domain
3. Update DNS records
4. SSL auto-configured!

---

## 📈 Performance Tips

### For Production:

1. **Upgrade Plan**
   - Faster instances
   - No cold starts
   - More memory

2. **Add Health Checks**
   - Already included: `/health`
   - Render monitors automatically

3. **Enable Auto-Deploy**
   - Already enabled by default
   - Push to deploy!

---

## 🎊 You're Done!

Your FastAPI app is now live on Render!

**Share your app:**
```
https://YOUR_APP_URL.onrender.com
```

**Next steps:**
- Share URL with users
- Test with real bank statements
- Monitor logs and performance
- Add more banks if needed

---

## 🆘 Need Help?

### Render Support
- https://render.com/docs
- https://community.render.com

### Check Service Status
- Dashboard → Your Service → Events
- View build logs
- Monitor metrics

---

**Deploy time: ~5-10 minutes total** ⏱️

**Happy Deploying! 🚀**

