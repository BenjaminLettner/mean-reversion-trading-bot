# VPS Deployment Guide for Mean Reversion Trading Bot

## 🌐 Public IP Deployment for TradingView Webhooks

TradingView requires a **public IP address** to send webhook alerts to your trading bot. This guide shows you how to deploy your bot to a VPS with a public IP.

## 🎯 Recommended VPS Providers

### **Budget-Friendly Options:**
- **DigitalOcean**: $5/month droplet (1GB RAM, 1 CPU)
- **Linode**: $5/month nanode (1GB RAM, 1 CPU)
- **Vultr**: $2.50/month instance (512MB RAM, 1 CPU)
- **Hetzner**: €3.29/month CX11 (4GB RAM, 1 CPU)

### **Premium Options:**
- **AWS EC2**: t3.micro (1GB RAM, 2 CPU) - Free tier available
- **Google Cloud**: e2-micro (1GB RAM, 2 CPU) - Free tier available
- **Azure**: B1s (1GB RAM, 1 CPU)

## 🚀 Quick VPS Setup (Ubuntu 20.04/22.04)

### **1. Initial Server Setup**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Install Git
sudo apt install git -y

# Logout and login again for Docker group changes
```

### **2. Clone and Deploy**

```bash
# Clone your repository
git clone https://github.com/YOUR_USERNAME/mean-reversion-trading-bot.git
cd mean-reversion-trading-bot

# Copy environment template
cp .env.template .env

# Edit environment variables
nano .env

# Deploy the bot
./scripts/vps_deploy.sh
```

### **3. Configure Firewall**

```bash
# Allow SSH (port 22)
sudo ufw allow 22

# Allow webhook port (8080)
sudo ufw allow 8080

# Allow dashboard port (3000)
sudo ufw allow 3000

# Enable firewall
sudo ufw enable
```

## 🔒 SSL Certificate Setup (Recommended)

For production use, set up SSL certificates for secure webhooks:

### **Option 1: Let's Encrypt (Free)**

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Install Nginx
sudo apt install nginx -y

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Configure Nginx reverse proxy (see nginx.conf in configs/)
```

### **Option 2: Cloudflare (Free)**

1. Point your domain to Cloudflare
2. Enable "Full (strict)" SSL mode
3. Use Cloudflare's origin certificates

## 📡 TradingView Webhook Configuration

Once deployed, your webhook endpoints will be:

- **Webhook URL**: `https://your-domain.com/webhook`
- **Status URL**: `https://your-domain.com/status`
- **Dashboard**: `https://your-domain.com:3000`

### **TradingView Alert Setup:**

1. **Create Alert** in TradingView
2. **Set Webhook URL**: `https://your-domain.com/webhook`
3. **Message Format**:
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

## 🐳 Docker Deployment Commands

### **Production Deployment**
```bash
# Start all services
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Update deployment
git pull
docker-compose build --no-cache
docker-compose up -d
```

### **Development Deployment**
```bash
# Start with development settings
docker-compose -f docker-compose.dev.yml up -d

# Enable debug mode
export DEBUG=true
docker-compose up -d
```

## 📊 Monitoring and Maintenance

### **Health Checks**
```bash
# Check service status
curl https://your-domain.com/status

# Check webhook endpoint
curl -X POST https://your-domain.com/webhook -d '{"test": "message"}'

# View container status
docker-compose ps
```

### **Log Management**
```bash
# View webhook logs
docker-compose logs webhook-server

# View trading bot logs
docker-compose logs trading-bot

# Clear old logs
docker system prune -f
```

### **Backup Strategy**
```bash
# Backup database
docker-compose exec postgres pg_dump -U trader tradingdb > backup.sql

# Backup configuration
tar -czf config_backup.tar.gz config/ .env

# Automated backup script (see scripts/backup.sh)
```

## 🚨 Security Best Practices

### **1. Environment Variables**
- Never commit `.env` files to Git
- Use strong passwords for database
- Set secure webhook secrets

### **2. Firewall Configuration**
- Only open necessary ports
- Use fail2ban for SSH protection
- Consider VPN access for admin tasks

### **3. Regular Updates**
```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Update Docker images
docker-compose pull
docker-compose up -d
```

## 🔧 Troubleshooting

### **Common Issues:**

**1. Webhook not receiving data**
- Check firewall settings
- Verify SSL certificate
- Test endpoint with curl

**2. Docker containers not starting**
- Check disk space: `df -h`
- Check memory: `free -h`
- View logs: `docker-compose logs`

**3. Database connection issues**
- Verify PostgreSQL is running
- Check connection string in .env
- Reset database: `docker-compose down -v`

### **Performance Optimization**

```bash
# Monitor resource usage
htop
docker stats

# Optimize Docker
docker system prune -f
docker volume prune -f

# Database optimization
docker-compose exec postgres vacuumdb -U trader -d tradingdb
```

## 📈 Scaling Options

### **Horizontal Scaling**
- Load balancer (Nginx/HAProxy)
- Multiple webhook servers
- Database clustering

### **Vertical Scaling**
- Upgrade VPS resources
- Optimize Docker resource limits
- Database performance tuning

## 🎯 Cost Optimization

### **Monthly Costs (Estimated)**
- **Basic VPS**: $5-10/month
- **Domain**: $10-15/year
- **SSL Certificate**: Free (Let's Encrypt)
- **Monitoring**: Free (Grafana/Prometheus)

### **Cost Reduction Tips**
- Use spot instances (AWS/GCP)
- Optimize Docker image sizes
- Implement log rotation
- Use CDN for static assets

## 📞 Support and Monitoring

### **Monitoring Setup**
- **Grafana**: Performance dashboards
- **Prometheus**: Metrics collection
- **Alertmanager**: Error notifications

### **Notification Channels**
- Email alerts for errors
- Discord/Slack integration
- SMS for critical issues

---

## 🚀 Quick Start Commands

```bash
# 1. Clone repository
git clone https://github.com/YOUR_USERNAME/mean-reversion-trading-bot.git

# 2. Configure environment
cp .env.template .env && nano .env

# 3. Deploy
./scripts/vps_deploy.sh

# 4. Test webhook
curl -X POST https://your-domain.com/webhook -d '{"test": "message"}'

# 5. Set up TradingView alerts with your webhook URL
```

Your trading bot will be accessible at:
- **Webhook**: `https://your-domain.com/webhook`
- **Dashboard**: `https://your-domain.com:3000`
- **Status**: `https://your-domain.com/status`
