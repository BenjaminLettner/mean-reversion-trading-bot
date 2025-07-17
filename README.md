# Mean Reversion Trading Bot

A comprehensive Pine Script v6 trading bot implementing a sophisticated mean reversion strategy with Docker support for easy deployment and management.

## 🚀 Features

- **Advanced Mean Reversion Strategy**: Combines RSI, Bollinger Bands, ATR, and EMA indicators
- **Risk Management**: Built-in position sizing, stop losses, and drawdown protection
- **Multi-timeframe Support**: Optimized for various trading timeframes
- **Real-time Alerts**: TradingView alert integration for live trading
- **Performance Metrics**: Comprehensive backtesting and performance tracking
- **Docker Support**: Containerized deployment for consistent environments
- **Automated Backtesting**: Python scripts for strategy validation

## 📊 Strategy Overview

The mean reversion strategy operates on the principle that asset prices tend to return to their statistical mean after extreme deviations. Key components:

### Core Indicators
- **RSI (Relative Strength Index)**: 14-period RSI for momentum analysis
- **Bollinger Bands**: 20-period with 2.0 standard deviation for volatility bands
- **ATR (Average True Range)**: 14-period for dynamic stop losses and position sizing
- **EMA (Exponential Moving Averages)**: 20/100 period for trend filtering

### Entry Conditions
- **Long**: RSI < 30 + Price touches lower Bollinger Band + Above long-term EMA
- **Short**: RSI > 70 + Price touches upper Bollinger Band + Below long-term EMA

### Risk Management
- Maximum 2% risk per trade
- ATR-based stop losses (1.5x ATR)
- 20% maximum drawdown protection
- Dynamic position sizing based on volatility

## 🛠️ Installation

### Prerequisites
- Docker and Docker Compose
- TradingView account (for Pine Script deployment)
- Python 3.9+ (for backtesting tools)

### Quick Start

1. **Clone the repository**:
```bash
git clone <your-repo-url>
cd TradeBot
```

2. **Build and run with Docker**:
```bash
docker-compose up -d
```

3. **Deploy Pine Script to TradingView**:
   - Copy the content from `strategies/mean_reversion_strategy.pine`
   - Paste into TradingView Pine Script Editor
   - Save and apply to your chart

## 📁 Project Structure

```
TradeBot/
├── strategies/
│   ├── mean_reversion_strategy.pine    # Main Pine Script strategy
│   └── indicators/                     # Custom indicators
├── backtesting/
│   ├── backtest_runner.py             # Python backtesting framework
│   ├── performance_analyzer.py        # Performance metrics analysis
│   └── data/                          # Historical data storage
├── docker/
│   ├── Dockerfile                     # Main container configuration
│   └── docker-compose.yml            # Multi-service orchestration
├── config/
│   ├── strategy_config.json          # Strategy parameters
│   └── risk_config.json              # Risk management settings
├── scripts/
│   ├── deploy.sh                      # Deployment automation
│   └── monitor.sh                     # Performance monitoring
├── docs/
│   ├── strategy_guide.md              # Detailed strategy documentation
│   └── api_reference.md               # API documentation
└── tests/
    ├── test_strategy.py               # Strategy unit tests
    └── test_risk_management.py        # Risk management tests
```

## 🎯 Performance Targets

Based on comprehensive backtesting, the strategy targets:

- **Win Rate**: >65% (excellent strategies achieve >75%)
- **Profit Factor**: >1.8 (excellent >2.5)
- **Sharpe Ratio**: >1.5 (excellent >2.5)
- **Maximum Drawdown**: <15% (excellent <10%)
- **Monthly Returns**: 6-8% average

## 🔧 Configuration

### Strategy Parameters

Key parameters can be adjusted in the Pine Script or via configuration files:

```json
{
  "rsi_length": 14,
  "rsi_oversold": 30,
  "rsi_overbought": 70,
  "bb_length": 20,
  "bb_multiplier": 2.0,
  "ema_short": 20,
  "ema_long": 100,
  "atr_length": 14,
  "max_risk_per_trade": 2.0,
  "max_drawdown": 20.0
}
```

### Risk Management

```json
{
  "position_sizing": "atr_based",
  "max_risk_per_trade": 2.0,
  "max_total_exposure": 10.0,
  "stop_loss_multiplier": 1.5,
  "take_profit_multiplier": 2.0,
  "emergency_drawdown_limit": 20.0
}
```

## 📈 Usage

### TradingView Deployment

1. Open TradingView and navigate to Pine Script Editor
2. Copy the entire content from `strategies/mean_reversion_strategy.pine`
3. Paste into the editor and save
4. Apply to your desired chart and timeframe
5. Configure alerts for automated trading

### Backtesting

Run comprehensive backtests using the Python framework:

```bash
# Run backtesting suite
python backtesting/backtest_runner.py --symbol BTCUSD --timeframe 1h --start 2023-01-01

# Analyze performance
python backtesting/performance_analyzer.py --results results/backtest_results.json
```

### Live Trading Setup

1. **Configure TradingView Alerts**:
   - Set up alerts for entry and exit signals
   - Configure webhook URLs for broker integration

2. **Monitor Performance**:
   ```bash
   ./scripts/monitor.sh
   ```

## 🐳 Docker Deployment

### Development Environment

```bash
# Start development environment
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose logs -f trading-bot
```

### Production Deployment

```bash
# Deploy to production
docker-compose -f docker-compose.prod.yml up -d

# Scale services
docker-compose scale backtesting=3
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run all tests
python -m pytest tests/

# Run specific test categories
python -m pytest tests/test_strategy.py -v
python -m pytest tests/test_risk_management.py -v
```

## 📊 Monitoring & Analytics

### Performance Dashboard

Access the performance dashboard at `http://localhost:8080` after running:

```bash
docker-compose up dashboard
```

### Key Metrics Tracking

- Real-time P&L tracking
- Win rate and profit factor monitoring
- Drawdown alerts
- Trade execution analytics

## 🔒 Security & Best Practices

- **API Keys**: Store in environment variables, never in code
- **Risk Limits**: Implement multiple layers of risk protection
- **Monitoring**: Set up alerts for unusual trading activity
- **Backup**: Regular strategy and configuration backups

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This trading bot is for educational and research purposes. Trading involves substantial risk of loss. Past performance does not guarantee future results. Always test thoroughly with paper trading before using real capital.

## 🆘 Support

- **Documentation**: Check the `docs/` directory for detailed guides
- **Issues**: Report bugs and feature requests via GitHub Issues
- **Community**: Join our Discord server for discussions and support

## 🔄 Version History

- **v1.0.0**: Initial release with mean reversion strategy
- **v1.1.0**: Added Docker support and backtesting framework
- **v1.2.0**: Enhanced risk management and performance monitoring

---

**Happy Trading! 📈**
