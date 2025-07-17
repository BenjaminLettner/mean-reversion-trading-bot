#!/bin/bash

# VPS Deployment Script for Mean Reversion Trading Bot
# Automated deployment for Ubuntu 20.04/22.04 VPS

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="mean-reversion-trading-bot"
DOMAIN=${DOMAIN:-"localhost"}
EMAIL=${EMAIL:-"admin@example.com"}
ENABLE_SSL=${ENABLE_SSL:-"false"}

# Functions
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if running as root
check_root() {
    if [[ $EUID -eq 0 ]]; then
        error "This script should not be run as root. Please run as a regular user with sudo privileges."
    fi
}

# Check system requirements
check_requirements() {
    log "Checking system requirements..."
    
    # Check OS
    if [[ ! -f /etc/os-release ]]; then
        error "Cannot determine OS version"
    fi
    
    . /etc/os-release
    if [[ "$ID" != "ubuntu" ]]; then
        warning "This script is optimized for Ubuntu. Proceed with caution."
    fi
    
    # Check available memory
    MEMORY=$(free -m | awk 'NR==2{printf "%.0f", $2}')
    if [[ $MEMORY -lt 512 ]]; then
        error "Minimum 512MB RAM required. Current: ${MEMORY}MB"
    fi
    
    # Check available disk space
    DISK=$(df / | awk 'NR==2{printf "%.0f", $4/1024}')
    if [[ $DISK -lt 2048 ]]; then
        error "Minimum 2GB free disk space required. Current: ${DISK}MB"
    fi
    
    success "System requirements check passed"
}

# Install Docker
install_docker() {
    if command -v docker &> /dev/null; then
        log "Docker already installed"
        return
    fi
    
    log "Installing Docker..."
    
    # Update package index
    sudo apt-get update
    
    # Install prerequisites
    sudo apt-get install -y \
        apt-transport-https \
        ca-certificates \
        curl \
        gnupg \
        lsb-release
    
    # Add Docker GPG key
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
    
    # Add Docker repository
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    
    # Install Docker
    sudo apt-get update
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io
    
    # Add user to docker group
    sudo usermod -aG docker $USER
    
    success "Docker installed successfully"
}

# Install Docker Compose
install_docker_compose() {
    if command -v docker-compose &> /dev/null; then
        log "Docker Compose already installed"
        return
    fi
    
    log "Installing Docker Compose..."
    
    # Download Docker Compose
    sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    
    # Make executable
    sudo chmod +x /usr/local/bin/docker-compose
    
    # Create symlink
    sudo ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose
    
    success "Docker Compose installed successfully"
}

# Configure firewall
configure_firewall() {
    log "Configuring firewall..."
    
    # Install UFW if not present
    if ! command -v ufw &> /dev/null; then
        sudo apt-get install -y ufw
    fi
    
    # Reset UFW to defaults
    sudo ufw --force reset
    
    # Set default policies
    sudo ufw default deny incoming
    sudo ufw default allow outgoing
    
    # Allow SSH
    sudo ufw allow 22/tcp
    
    # Allow HTTP and HTTPS
    sudo ufw allow 80/tcp
    sudo ufw allow 443/tcp
    
    # Allow webhook port
    sudo ufw allow 8080/tcp
    
    # Allow dashboard port
    sudo ufw allow 3000/tcp
    
    # Allow monitoring ports
    sudo ufw allow 9090/tcp  # Prometheus
    sudo ufw allow 3001/tcp  # Grafana
    
    # Enable firewall
    sudo ufw --force enable
    
    success "Firewall configured successfully"
}

# Install Nginx (optional)
install_nginx() {
    if [[ "$ENABLE_SSL" != "true" ]]; then
        log "Skipping Nginx installation (SSL disabled)"
        return
    fi
    
    log "Installing Nginx..."
    
    sudo apt-get update
    sudo apt-get install -y nginx
    
    # Start and enable Nginx
    sudo systemctl start nginx
    sudo systemctl enable nginx
    
    success "Nginx installed successfully"
}

# Setup SSL certificate
setup_ssl() {
    if [[ "$ENABLE_SSL" != "true" ]]; then
        log "Skipping SSL setup (SSL disabled)"
        return
    fi
    
    if [[ "$DOMAIN" == "localhost" ]]; then
        warning "Cannot setup SSL for localhost. Please set DOMAIN environment variable."
        return
    fi
    
    log "Setting up SSL certificate for $DOMAIN..."
    
    # Install Certbot
    sudo apt-get install -y certbot python3-certbot-nginx
    
    # Get SSL certificate
    sudo certbot --nginx -d $DOMAIN --email $EMAIL --agree-tos --non-interactive
    
    # Setup auto-renewal
    sudo systemctl enable certbot.timer
    
    success "SSL certificate configured successfully"
}

# Create production environment file
create_env_file() {
    log "Creating production environment file..."
    
    if [[ ! -f .env ]]; then
        cp .env.template .env
        
        # Generate random secrets
        WEBHOOK_SECRET=$(openssl rand -hex 32)
        JWT_SECRET=$(openssl rand -hex 32)
        POSTGRES_PASSWORD=$(openssl rand -hex 16)
        
        # Update .env file
        sed -i "s/your_webhook_secret_here/$WEBHOOK_SECRET/" .env
        sed -i "s/your_jwt_secret_key_here/$JWT_SECRET/" .env
        sed -i "s/trading123/$POSTGRES_PASSWORD/" .env
        sed -i "s/ENVIRONMENT=development/ENVIRONMENT=production/" .env
        sed -i "s/DEBUG=false/DEBUG=false/" .env
        
        success "Environment file created with secure secrets"
    else
        log "Environment file already exists"
    fi
}

# Create production Docker Compose file
create_production_compose() {
    log "Creating production Docker Compose configuration..."
    
    cat > docker-compose.prod.yml << EOF
version: '3.8'

services:
  # TradingView webhook server for automation
  webhook-server:
    build: .
    container_name: tradingview-webhook-prod
    restart: unless-stopped
    command: python src/webhook_server.py
    ports:
      - "8080:8080"
    environment:
      - ENVIRONMENT=production
      - LOG_LEVEL=INFO
      - ENABLE_LIVE_TRADING=false
      - POSTGRES_URL=postgresql://trader:\${POSTGRES_PASSWORD}@postgres:5432/tradingdb
    env_file:
      - .env
    volumes:
      - ./src:/app/src
      - ./logs:/app/logs
      - ./data:/app/data
    depends_on:
      - postgres
      - redis
    networks:
      - trading-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # PostgreSQL for trade history and analytics
  postgres:
    image: postgres:15-alpine
    container_name: trading-postgres-prod
    restart: unless-stopped
    environment:
      - POSTGRES_DB=tradingdb
      - POSTGRES_USER=trader
      - POSTGRES_PASSWORD=\${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init_db.sql:/docker-entrypoint-initdb.d/init_db.sql
    networks:
      - trading-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U trader -d tradingdb"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Redis for caching and session management
  redis:
    image: redis:7-alpine
    container_name: trading-redis-prod
    restart: unless-stopped
    command: redis-server --appendonly yes --requirepass \${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    networks:
      - trading-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Performance monitoring dashboard
  dashboard:
    build: .
    container_name: trading-dashboard-prod
    restart: unless-stopped
    command: python dashboard/app.py
    ports:
      - "3000:3000"
    environment:
      - ENVIRONMENT=production
      - POSTGRES_URL=postgresql://trader:\${POSTGRES_PASSWORD}@postgres:5432/tradingdb
      - REDIS_URL=redis://:\${REDIS_PASSWORD}@redis:6379
    env_file:
      - .env
    volumes:
      - ./dashboard:/app/dashboard
    depends_on:
      - postgres
      - redis
    networks:
      - trading-network

  # Prometheus for metrics collection
  prometheus:
    image: prom/prometheus:latest
    container_name: trading-prometheus-prod
    restart: unless-stopped
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=200h'
      - '--web.enable-lifecycle'
    networks:
      - trading-network

  # Grafana for visualization
  grafana:
    image: grafana/grafana:latest
    container_name: trading-grafana-prod
    restart: unless-stopped
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=\${GRAFANA_ADMIN_PASSWORD}
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/provisioning:/etc/grafana/provisioning
    networks:
      - trading-network

volumes:
  postgres_data:
  redis_data:
  prometheus_data:
  grafana_data:

networks:
  trading-network:
    driver: bridge
EOF
    
    success "Production Docker Compose file created"
}

# Create Nginx configuration
create_nginx_config() {
    if [[ "$ENABLE_SSL" != "true" ]]; then
        return
    fi
    
    log "Creating Nginx configuration..."
    
    sudo tee /etc/nginx/sites-available/$PROJECT_NAME << EOF
server {
    listen 80;
    server_name $DOMAIN;
    
    # Redirect HTTP to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name $DOMAIN;
    
    # SSL configuration will be added by Certbot
    
    # Webhook endpoint
    location /webhook {
        proxy_pass http://localhost:8080/webhook;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
    
    # Status endpoint
    location /status {
        proxy_pass http://localhost:8080/status;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
    
    # Dashboard
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # Monitoring endpoints
    location /prometheus {
        proxy_pass http://localhost:9090;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
    
    location /grafana {
        proxy_pass http://localhost:3001;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
    
    # Enable the site
    sudo ln -sf /etc/nginx/sites-available/$PROJECT_NAME /etc/nginx/sites-enabled/
    
    # Remove default site
    sudo rm -f /etc/nginx/sites-enabled/default
    
    # Test Nginx configuration
    sudo nginx -t
    
    # Reload Nginx
    sudo systemctl reload nginx
    
    success "Nginx configuration created and enabled"
}

# Deploy the application
deploy_application() {
    log "Deploying trading bot application..."
    
    # Create necessary directories
    mkdir -p logs data results config monitoring/grafana/provisioning
    
    # Build and start services
    docker-compose -f docker-compose.prod.yml build --no-cache
    docker-compose -f docker-compose.prod.yml up -d
    
    # Wait for services to start
    log "Waiting for services to start..."
    sleep 30
    
    # Check service health
    if curl -f http://localhost:8080/health &> /dev/null; then
        success "Webhook server is healthy"
    else
        warning "Webhook server health check failed"
    fi
    
    if curl -f http://localhost:3000 &> /dev/null; then
        success "Dashboard is accessible"
    else
        warning "Dashboard is not accessible"
    fi
    
    success "Application deployed successfully"
}

# Create monitoring configuration
create_monitoring_config() {
    log "Creating monitoring configuration..."
    
    mkdir -p monitoring
    
    # Prometheus configuration
    cat > monitoring/prometheus.yml << EOF
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'webhook-server'
    static_configs:
      - targets: ['webhook-server:8080']
  
  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']
      
  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']
EOF
    
    success "Monitoring configuration created"
}

# Display deployment information
display_deployment_info() {
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  VPS DEPLOYMENT COMPLETED SUCCESSFULLY${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "${BLUE}🌐 Service URLs:${NC}"
    
    if [[ "$ENABLE_SSL" == "true" && "$DOMAIN" != "localhost" ]]; then
        echo "  • Webhook URL: https://$DOMAIN/webhook"
        echo "  • Status URL: https://$DOMAIN/status"
        echo "  • Dashboard: https://$DOMAIN"
        echo "  • Grafana: https://$DOMAIN/grafana"
        echo "  • Prometheus: https://$DOMAIN/prometheus"
    else
        echo "  • Webhook URL: http://$DOMAIN:8080/webhook"
        echo "  • Status URL: http://$DOMAIN:8080/status"
        echo "  • Dashboard: http://$DOMAIN:3000"
        echo "  • Grafana: http://$DOMAIN:3001"
        echo "  • Prometheus: http://$DOMAIN:9090"
    fi
    
    echo ""
    echo -e "${BLUE}🔧 Management Commands:${NC}"
    echo "  • View logs: docker-compose -f docker-compose.prod.yml logs -f"
    echo "  • Stop services: docker-compose -f docker-compose.prod.yml down"
    echo "  • Restart services: docker-compose -f docker-compose.prod.yml restart"
    echo "  • Update deployment: git pull && docker-compose -f docker-compose.prod.yml up -d --build"
    echo ""
    echo -e "${BLUE}📊 TradingView Setup:${NC}"
    echo "  1. Create alert in TradingView"
    echo "  2. Set webhook URL to your webhook endpoint above"
    echo "  3. Use JSON message format for alerts"
    echo ""
    echo -e "${YELLOW}⚠️  Important Notes:${NC}"
    echo "  • Update DNS records to point to this server's IP"
    echo "  • Configure TradingView alerts with your webhook URL"
    echo "  • Monitor logs for any issues"
    echo "  • Set up regular backups"
    echo ""
}

# Main deployment function
main() {
    log "Starting VPS deployment of $PROJECT_NAME..."
    
    # Run deployment steps
    check_root
    check_requirements
    install_docker
    install_docker_compose
    configure_firewall
    install_nginx
    create_env_file
    create_production_compose
    create_monitoring_config
    create_nginx_config
    deploy_application
    setup_ssl
    display_deployment_info
    
    success "VPS deployment completed successfully!"
}

# Handle script arguments
case "${1:-deploy}" in
    "deploy")
        main
        ;;
    "update")
        log "Updating deployment..."
        git pull
        docker-compose -f docker-compose.prod.yml build --no-cache
        docker-compose -f docker-compose.prod.yml up -d
        success "Deployment updated successfully"
        ;;
    "stop")
        log "Stopping all services..."
        docker-compose -f docker-compose.prod.yml down
        success "All services stopped"
        ;;
    "restart")
        log "Restarting all services..."
        docker-compose -f docker-compose.prod.yml restart
        success "All services restarted"
        ;;
    "logs")
        docker-compose -f docker-compose.prod.yml logs -f
        ;;
    "status")
        docker-compose -f docker-compose.prod.yml ps
        ;;
    "backup")
        log "Creating backup..."
        mkdir -p backups
        docker-compose -f docker-compose.prod.yml exec postgres pg_dump -U trader tradingdb > backups/backup_$(date +%Y%m%d_%H%M%S).sql
        tar -czf backups/config_backup_$(date +%Y%m%d_%H%M%S).tar.gz config/ .env
        success "Backup created successfully"
        ;;
    "clean")
        log "Cleaning up deployment..."
        docker-compose -f docker-compose.prod.yml down -v
        docker system prune -f
        success "Cleanup completed"
        ;;
    *)
        echo "Usage: $0 {deploy|update|stop|restart|logs|status|backup|clean}"
        exit 1
        ;;
esac
