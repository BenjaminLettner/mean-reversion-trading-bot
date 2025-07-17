#!/bin/bash

# Mean Reversion Trading Bot Deployment Script
# Automates the deployment process for the trading bot

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="mean-reversion-bot"
DOCKER_COMPOSE_FILE="docker-compose.yml"
BACKUP_DIR="backups"
LOG_FILE="logs/deployment.log"

# Functions
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$LOG_FILE"
    exit 1
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a "$LOG_FILE"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1" | tee -a "$LOG_FILE"
}

# Create necessary directories
create_directories() {
    log "Creating necessary directories..."
    mkdir -p logs data results config backups
    mkdir -p data/{historical,live,cache}
    mkdir -p results/{backtests,reports,exports}
    success "Directories created successfully"
}

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
    fi
    
    # Check if Docker daemon is running
    if ! docker info &> /dev/null; then
        error "Docker daemon is not running. Please start Docker first."
    fi
    
    success "Prerequisites check passed"
}

# Backup existing deployment
backup_deployment() {
    if [ -d "data" ] || [ -d "logs" ]; then
        log "Creating backup of existing deployment..."
        BACKUP_NAME="backup_$(date +%Y%m%d_%H%M%S)"
        mkdir -p "$BACKUP_DIR/$BACKUP_NAME"
        
        [ -d "data" ] && cp -r data "$BACKUP_DIR/$BACKUP_NAME/"
        [ -d "logs" ] && cp -r logs "$BACKUP_DIR/$BACKUP_NAME/"
        [ -f "config/strategy_config.json" ] && cp config/strategy_config.json "$BACKUP_DIR/$BACKUP_NAME/"
        
        success "Backup created: $BACKUP_DIR/$BACKUP_NAME"
    fi
}

# Build Docker images
build_images() {
    log "Building Docker images..."
    docker-compose build --no-cache
    success "Docker images built successfully"
}

# Deploy services
deploy_services() {
    log "Deploying services..."
    
    # Stop existing services
    docker-compose down
    
    # Start core services first
    log "Starting core services (Redis, PostgreSQL)..."
    docker-compose up -d redis postgres
    
    # Wait for databases to be ready
    log "Waiting for databases to be ready..."
    sleep 30
    
    # Start application services
    log "Starting application services..."
    docker-compose up -d trading-bot backtesting
    
    # Start monitoring services
    log "Starting monitoring services..."
    docker-compose up -d dashboard prometheus grafana
    
    success "All services deployed successfully"
}

# Health check
health_check() {
    log "Performing health checks..."
    
    # Check if containers are running
    CONTAINERS=("trading-redis" "trading-postgres" "mean-reversion-bot" "trading-backtesting")
    
    for container in "${CONTAINERS[@]}"; do
        if docker ps | grep -q "$container"; then
            success "$container is running"
        else
            error "$container is not running"
        fi
    done
    
    # Check service endpoints
    log "Checking service endpoints..."
    
    # Wait for services to be ready
    sleep 10
    
    # Check main application
    if curl -f http://localhost:8080/health &> /dev/null; then
        success "Main application is healthy"
    else
        warning "Main application health check failed"
    fi
    
    # Check dashboard
    if curl -f http://localhost:3000 &> /dev/null; then
        success "Dashboard is accessible"
    else
        warning "Dashboard is not accessible"
    fi
}

# Initialize database
init_database() {
    log "Initializing database..."
    
    # Wait for PostgreSQL to be ready
    sleep 10
    
    # Run database migrations
    docker-compose exec -T postgres psql -U trader -d tradingdb -c "
        CREATE TABLE IF NOT EXISTS trades (
            id SERIAL PRIMARY KEY,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            symbol VARCHAR(20) NOT NULL,
            side VARCHAR(10) NOT NULL,
            entry_price DECIMAL(20,8) NOT NULL,
            exit_price DECIMAL(20,8),
            quantity DECIMAL(20,8) NOT NULL,
            pnl DECIMAL(20,8),
            status VARCHAR(20) DEFAULT 'open'
        );
        
        CREATE TABLE IF NOT EXISTS performance_metrics (
            id SERIAL PRIMARY KEY,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_trades INTEGER,
            win_rate DECIMAL(5,2),
            profit_factor DECIMAL(10,4),
            max_drawdown DECIMAL(5,2),
            total_pnl DECIMAL(20,8)
        );
        
        CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp);
        CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol);
    "
    
    success "Database initialized successfully"
}

# Setup monitoring
setup_monitoring() {
    log "Setting up monitoring..."
    
    # Create monitoring configuration
    mkdir -p monitoring/grafana/provisioning/{dashboards,datasources}
    
    # Create Prometheus configuration
    cat > monitoring/prometheus.yml << EOF
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'trading-bot'
    static_configs:
      - targets: ['trading-bot:8080']
  
  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']
EOF
    
    success "Monitoring setup completed"
}

# Display deployment info
display_info() {
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  DEPLOYMENT COMPLETED SUCCESSFULLY${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "${BLUE}Service URLs:${NC}"
    echo "  • Main Application: http://localhost:8080"
    echo "  • Dashboard: http://localhost:3000"
    echo "  • Jupyter Notebook: http://localhost:8888"
    echo "  • Grafana: http://localhost:3001 (admin/admin)"
    echo "  • Prometheus: http://localhost:9090"
    echo ""
    echo -e "${BLUE}Database Connection:${NC}"
    echo "  • Host: localhost:5432"
    echo "  • Database: tradingdb"
    echo "  • Username: trader"
    echo "  • Password: trading123"
    echo ""
    echo -e "${BLUE}Useful Commands:${NC}"
    echo "  • View logs: docker-compose logs -f"
    echo "  • Stop services: docker-compose down"
    echo "  • Restart services: docker-compose restart"
    echo "  • Run backtest: docker-compose exec trading-bot python backtesting/backtest_runner.py"
    echo ""
    echo -e "${YELLOW}Next Steps:${NC}"
    echo "  1. Configure your strategy parameters in config/strategy_config.json"
    echo "  2. Copy the Pine Script to TradingView"
    echo "  3. Set up alerts in TradingView"
    echo "  4. Monitor performance via the dashboard"
    echo ""
}

# Main deployment function
main() {
    log "Starting deployment of $PROJECT_NAME..."
    
    # Create log file
    mkdir -p logs
    touch "$LOG_FILE"
    
    # Run deployment steps
    create_directories
    check_prerequisites
    backup_deployment
    setup_monitoring
    build_images
    deploy_services
    init_database
    health_check
    display_info
    
    success "Deployment completed successfully!"
}

# Handle script arguments
case "${1:-deploy}" in
    "deploy")
        main
        ;;
    "stop")
        log "Stopping all services..."
        docker-compose down
        success "All services stopped"
        ;;
    "restart")
        log "Restarting all services..."
        docker-compose restart
        success "All services restarted"
        ;;
    "logs")
        docker-compose logs -f
        ;;
    "status")
        docker-compose ps
        ;;
    "backup")
        backup_deployment
        ;;
    "clean")
        log "Cleaning up deployment..."
        docker-compose down -v
        docker system prune -f
        success "Cleanup completed"
        ;;
    *)
        echo "Usage: $0 {deploy|stop|restart|logs|status|backup|clean}"
        exit 1
        ;;
esac
