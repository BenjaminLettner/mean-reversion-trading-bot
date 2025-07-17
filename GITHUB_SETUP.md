# GitHub Repository Setup Guide

## 🚀 Quick GitHub Setup

### Step 1: Create GitHub Repository

1. **Go to GitHub.com** and sign in
2. **Click "New Repository"**
3. **Repository name**: `mean-reversion-trading-bot`
4. **Description**: `Advanced Pine Script v6 mean reversion trading bot with TradingView webhook automation`
5. **Set to Public** (or Private if you prefer)
6. **Don't initialize** with README (we already have one)
7. **Click "Create Repository"**

### Step 2: Push Your Code to GitHub

```bash
# Add all files to git
git add .

# Commit your changes
git commit -m "Initial commit: Mean Reversion Trading Bot v6

- Complete Pine Script v6 strategy with RSI, Bollinger Bands, ATR, EMA
- Docker containerization with PostgreSQL, Redis, Grafana
- Python backtesting framework with comprehensive metrics
- TradingView webhook automation system
- VPS deployment scripts and documentation
- Production-ready configuration"

# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/mean-reversion-trading-bot.git

# Push to GitHub
git push -u origin main
```

### Step 3: Repository Structure

Your repository will contain:

```
mean-reversion-trading-bot/
├── .github/
│   └── workflows/
│       └── deploy.yml                 # GitHub Actions deployment
├── strategies/
│   └── mean_reversion_strategy.pine   # Pine Script strategy
├── src/
│   └── webhook_server.py              # Webhook automation server
├── backtesting/
│   └── backtest_runner.py             # Python backtesting framework
├── scripts/
│   ├── deploy.sh                      # Local deployment
│   └── vps_deploy.sh                  # VPS deployment
├── config/
│   └── strategy_config.json           # Strategy configuration
├── docs/
│   └── tradingview_setup.md           # TradingView setup guide
├── docker-compose.yml                 # Development deployment
├── Dockerfile                         # Container configuration
├── requirements.txt                   # Python dependencies
├── README.md                          # Main documentation
├── DEPLOYMENT.md                      # VPS deployment guide
├── GITHUB_SETUP.md                    # This file
├── .gitignore                         # Git ignore rules
└── .env.template                      # Environment template
```

## 🌐 VPS Deployment Options

### Option 1: Manual VPS Deployment

1. **Get a VPS** (DigitalOcean, Linode, Vultr, etc.)
2. **SSH into your VPS**
3. **Clone your repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/mean-reversion-trading-bot.git
   cd mean-reversion-trading-bot
   ```
4. **Run deployment script**:
   ```bash
   ./scripts/vps_deploy.sh
   ```

### Option 2: One-Click Deployment

#### DigitalOcean App Platform
1. Connect your GitHub repository
2. Set environment variables
3. Deploy with one click

#### Heroku Deployment
```bash
# Install Heroku CLI
# Create Heroku app
heroku create your-trading-bot

# Set environment variables
heroku config:set ENVIRONMENT=production
heroku config:set ENABLE_LIVE_TRADING=false

# Deploy
git push heroku main
```

#### Railway Deployment
1. Connect GitHub repository
2. Set environment variables
3. Deploy automatically

### Option 3: GitHub Actions Deployment

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to VPS

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to VPS
      uses: appleboy/ssh-action@v0.1.5
      with:
        host: ${{ secrets.VPS_HOST }}
        username: ${{ secrets.VPS_USERNAME }}
        key: ${{ secrets.VPS_SSH_KEY }}
        script: |
          cd /home/ubuntu/mean-reversion-trading-bot
          git pull origin main
          ./scripts/vps_deploy.sh update
```

## 🔧 Environment Variables for VPS

Set these in your VPS `.env` file:

```bash
# Production settings
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# Database
POSTGRES_PASSWORD=your_secure_password_here
REDIS_PASSWORD=your_redis_password_here

# Security
TRADINGVIEW_WEBHOOK_SECRET=your_webhook_secret_here
JWT_SECRET_KEY=your_jwt_secret_here

# Trading
ENABLE_LIVE_TRADING=false
INITIAL_CAPITAL=10000
MAX_RISK_PER_TRADE=2.0

# Monitoring
GRAFANA_ADMIN_PASSWORD=your_grafana_password_here

# Domain (for SSL)
DOMAIN=your-domain.com
EMAIL=your-email@example.com
ENABLE_SSL=true
```

## 📊 Webhook URLs After Deployment

Once deployed, your webhook URLs will be:

### Without SSL (Development)
- **Webhook**: `http://YOUR_VPS_IP:8080/webhook`
- **Status**: `http://YOUR_VPS_IP:8080/status`
- **Dashboard**: `http://YOUR_VPS_IP:3000`

### With SSL (Production)
- **Webhook**: `https://your-domain.com/webhook`
- **Status**: `https://your-domain.com/status`
- **Dashboard**: `https://your-domain.com`

## 🎯 TradingView Alert Configuration

Use this webhook URL in TradingView alerts:

```
https://your-domain.com/webhook
```

Message format:
```json
{
  "action": "{{strategy.order.action}}",
  "symbol": "{{ticker}}",
  "price": "{{close}}",
  "quantity": "{{strategy.order.contracts}}",
  "timestamp": "{{time}}",
  "strategy": "mean_reversion",
  "rsi": "{{plot_01}}"
}
```

## 🔒 Security Checklist

- [ ] Strong passwords in `.env` file
- [ ] Firewall configured (ports 22, 80, 443, 8080)
- [ ] SSL certificate installed
- [ ] Webhook secret configured
- [ ] Database password changed from default
- [ ] Regular backups scheduled
- [ ] Monitoring alerts configured

## 📈 Monitoring Your Bot

### Health Checks
```bash
# Check webhook server
curl https://your-domain.com/status

# Check all services
docker-compose -f docker-compose.prod.yml ps
```

### View Logs
```bash
# Webhook server logs
docker-compose -f docker-compose.prod.yml logs webhook-server

# All services logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Performance Monitoring
- **Grafana**: `https://your-domain.com/grafana`
- **Prometheus**: `https://your-domain.com/prometheus`

## 🚨 Troubleshooting

### Common Issues

1. **Webhook not receiving alerts**
   - Check firewall settings
   - Verify SSL certificate
   - Test with curl

2. **Services not starting**
   - Check logs: `docker-compose logs`
   - Verify environment variables
   - Check disk space and memory

3. **Database connection errors**
   - Verify PostgreSQL is running
   - Check connection string
   - Reset database if needed

### Support Commands

```bash
# Restart all services
./scripts/vps_deploy.sh restart

# View service status
./scripts/vps_deploy.sh status

# Create backup
./scripts/vps_deploy.sh backup

# Clean up and redeploy
./scripts/vps_deploy.sh clean
./scripts/vps_deploy.sh deploy
```

## 🎉 Success Checklist

After deployment, verify:

- [ ] Repository pushed to GitHub
- [ ] VPS deployment successful
- [ ] Webhook endpoint accessible
- [ ] TradingView alerts configured
- [ ] SSL certificate working (if enabled)
- [ ] Monitoring dashboard accessible
- [ ] Logs showing webhook activity
- [ ] Database storing trade data

Your trading bot is now ready for production use with TradingView automation!
