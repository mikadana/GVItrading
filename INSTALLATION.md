# Installation Guide

Complete installation instructions for the Trading Decision Platform.

## System Requirements

### Minimum Requirements
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 500MB for application + data
- **Internet**: Required for market data fetching
- **OS**: Windows, macOS, or Linux

### Recommended Setup
- **Python**: 3.10 or 3.11
- **RAM**: 16GB for optimal performance
- **Processor**: Multi-core for parallel processing
- **Display**: 1920x1080 or higher resolution

## Installation Methods

### Method 1: Standard Installation (Recommended)

#### Step 1: Install Python

**Windows:**
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run installer
3. ✅ **Check "Add Python to PATH"**
4. Click "Install Now"

**Mac:**
```bash
# Using Homebrew
brew install python
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

#### Step 2: Verify Installation

```bash
python --version
# Should show Python 3.8+

pip --version
# Should show pip version
```

#### Step 3: Download Platform

Option A - Clone with Git:
```bash
git clone https://github.com/yourusername/trading-platform.git
cd trading-platform
```

Option B - Download ZIP:
1. Download ZIP file
2. Extract to desired location
3. Open terminal in extracted folder

#### Step 4: Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

#### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- streamlit
- pandas
- numpy
- yfinance
- scipy
- plotly
- matplotlib
- ta
- python-dateutil
- requests

#### Step 6: Create Data Directory

```bash
mkdir data
mkdir logs
```

#### Step 7: Test Installation

```bash
python test_modules.py
```

You should see all tests passing with ✓ marks.

#### Step 8: Launch Application

**Windows:**
```bash
run.bat
```

**Mac/Linux:**
```bash
chmod +x run.sh
./run.sh
```

**Or directly:**
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Method 2: Docker Installation (Advanced)

#### Step 1: Create Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create data directory
RUN mkdir -p data logs

# Expose Streamlit port
EXPOSE 8501

# Run application
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

#### Step 2: Build Image

```bash
docker build -t trading-platform .
```

#### Step 3: Run Container

```bash
docker run -p 8501:8501 -v $(pwd)/data:/app/data trading-platform
```

Access at `http://localhost:8501`

### Method 3: Conda Installation

#### Step 1: Create Conda Environment

```bash
conda create -n trading python=3.11
conda activate trading
```

#### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 3: Launch

```bash
streamlit run app.py
```

## Post-Installation Configuration

### 1. API Keys (Optional)

For enhanced functionality, configure API keys:

```bash
cp config_example.py config.py
```

Edit `config.py` and add your keys:
- USDA NASS API key
- Weather API key
- News API key (optional)

### 2. Verify Market Data Access

Launch the app and try fetching data for BTC-USD or other assets. If yfinance encounters issues, the app will use simulated data.

### 3. Configure Risk Parameters

In the app sidebar, set:
- Account size
- Risk per trade (recommend 2%)
- VaR confidence level
- Preferred assets

### 4. Test Signal Generation

1. Select 2-3 assets
2. Click "Refresh Data"
3. Check Quick Decision Dashboard for signals

## Troubleshooting Installation

### Python Not Found

**Error:** `'python' is not recognized...`

**Solution:**
1. Reinstall Python
2. ✅ Check "Add to PATH"
3. Restart terminal

### Pip Install Fails

**Error:** `pip: command not found`

**Solution:**
```bash
python -m ensurepip --upgrade
```

### Permission Denied (Mac/Linux)

**Error:** `Permission denied`

**Solution:**
```bash
chmod +x run.sh
# Or use sudo for pip
sudo pip install -r requirements.txt
```

### yfinance Connection Issues

**Error:** `Connection timeout` or `No data returned`

**Solution:**
1. Check internet connection
2. Try different asset symbol
3. Check if Yahoo Finance is accessible
4. Use VPN if regional blocking

### Streamlit Won't Start

**Error:** `streamlit: command not found`

**Solution:**
```bash
# Ensure virtual environment is activated
pip install --upgrade streamlit

# Or use full path
python -m streamlit run app.py
```

### Port Already in Use

**Error:** `Port 8501 is already in use`

**Solution:**
```bash
# Use different port
streamlit run app.py --server.port 8502

# Or kill existing process
# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:8501 | xargs kill
```

### Module Import Errors

**Error:** `ModuleNotFoundError: No module named 'X'`

**Solution:**
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall

# Or install specific package
pip install <missing-package>
```

## Upgrading

### Update Application

```bash
# If using Git
git pull origin main

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Update Python Packages

```bash
pip install --upgrade streamlit pandas numpy yfinance scipy plotly
```

## Uninstallation

### Remove Virtual Environment

```bash
# Deactivate environment
deactivate

# Delete directory
rm -rf venv  # Mac/Linux
rmdir /s venv  # Windows
```

### Remove Application

Simply delete the `trading_platform` directory.

### Clean Up System

```bash
# Remove pip cache
pip cache purge

# Remove downloaded data
rm -rf data/*
```

## Platform-Specific Notes

### Windows

- Use PowerShell or Command Prompt
- May need to run as Administrator for some operations
- Windows Defender may scan files (slows installation)
- Path separators use backslash `\`

### macOS

- Use Terminal
- May need to install Xcode Command Line Tools:
  ```bash
  xcode-select --install
  ```
- Python 2.7 comes pre-installed (use `python3`)
- May require allowing app in Security & Privacy

### Linux

- Usually easiest platform for Python development
- Most distributions have Python pre-installed
- May need `sudo` for system-wide packages
- Use package manager for dependencies

## Cloud Deployment

### Streamlit Cloud (Free)

1. Create account at [streamlit.io/cloud](https://streamlit.io/cloud)
2. Connect GitHub repository
3. Deploy with one click
4. Access via provided URL

### Heroku

```bash
# Create Procfile
echo "web: streamlit run app.py --server.port $PORT" > Procfile

# Deploy
heroku create your-app-name
git push heroku main
```

### AWS EC2

1. Launch EC2 instance (Ubuntu recommended)
2. SSH into instance
3. Install Python and dependencies
4. Clone repository
5. Run with screen or systemd service
6. Configure security group for port 8501

## Verification Checklist

After installation, verify:

- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip list`)
- [ ] Application starts without errors
- [ ] Browser opens to Streamlit interface
- [ ] Can select assets in sidebar
- [ ] Market data loads (or simulated data works)
- [ ] Technical indicators calculate
- [ ] Signals generate
- [ ] Charts display correctly
- [ ] All tabs accessible
- [ ] No console errors

## Next Steps

Once installed successfully:

1. Read [QUICKSTART.md](QUICKSTART.md) for first-time usage
2. Review [README.md](README.md) for full documentation
3. Try generating signals for test assets
4. Explore all tabs and features
5. Review [ADVANCED_USAGE.md](ADVANCED_USAGE.md) for customization

## Getting Help

If installation fails:

1. Check this troubleshooting section
2. Verify system requirements
3. Ensure Python version is correct
4. Try creating fresh virtual environment
5. Check firewall/antivirus settings
6. Review error messages carefully

## Performance Optimization

After installation, for better performance:

1. **Use SSD**: Install on SSD rather than HDD
2. **Close unused apps**: Free up RAM
3. **Update GPU drivers**: For better chart rendering
4. **Use wired connection**: More stable than WiFi
5. **Increase swap**: If low RAM (Linux)

## Security Recommendations

1. **Use virtual environment**: Isolate dependencies
2. **Don't run as admin**: Unless necessary
3. **Keep Python updated**: Security patches
4. **Use HTTPS**: For API calls
5. **Protect API keys**: Never commit to Git

## Common Installation Scenarios

### Scenario 1: Complete Beginner

**Simplest path:**
1. Install Python 3.11 from python.org
2. Download platform as ZIP
3. Open terminal in folder
4. Run: `pip install -r requirements.txt`
5. Run: `streamlit run app.py`

### Scenario 2: Experienced Developer

**Best practices:**
1. Use pyenv for Python version management
2. Create virtual environment
3. Install dependencies
4. Configure pre-commit hooks
5. Set up IDE (VS Code, PyCharm)

### Scenario 3: Production Deployment

**Professional setup:**
1. Use Docker container
2. Set up reverse proxy (nginx)
3. Configure SSL certificate
4. Set up monitoring (Grafana)
5. Implement backup strategy
6. Use production database (PostgreSQL)

---

## Quick Reference

**Essential Commands:**

```bash
# Install
pip install -r requirements.txt

# Run
streamlit run app.py

# Test
python test_modules.py

# Update
pip install --upgrade -r requirements.txt
```

**Directory Structure:**
```
trading_platform/
├── app.py              # Main app
├── modules/            # Core logic
├── utils/              # Utilities
├── data/               # Data storage
├── requirements.txt    # Dependencies
└── README.md           # Documentation
```

**Support Resources:**
- README.md - Full documentation
- QUICKSTART.md - Quick start guide
- ADVANCED_USAGE.md - Advanced features
- test_modules.py - Module testing

---

**Installation complete? Start trading:** `streamlit run app.py` 🚀
