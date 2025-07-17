# TradingView Setup & Troubleshooting Guide

## 🚀 Quick Setup Steps

### 1. Load the Strategy
1. Copy the entire content from `strategies/mean_reversion_strategy.pine`
2. Open TradingView Pine Script Editor
3. Paste the code and click "Add to Chart"

### 2. Choose the Right Market
**Recommended pairs for testing:**
- **Crypto**: BTC/USD, ETH/USD, BNB/USD (best results)
- **Forex**: EUR/USD, GBP/USD, USD/JPY
- **Stocks**: SPY, QQQ, AAPL

### 3. Set Optimal Timeframe
- **Primary**: 1 hour (recommended)
- **Alternative**: 4 hour, 15 minutes
- **Avoid**: 1 minute (too noisy)

## 🔧 Troubleshooting "No Data" Issue

### Common Causes:
1. **Wrong timeframe** - Switch to 1 hour
2. **Insufficient history** - Ensure chart has 200+ bars
3. **Market closed** - Try crypto markets (24/7)
4. **Strategy not applied** - Click "Add to Chart" again

### Quick Fix:
```pinescript
// Add this at the top if you have issues:
//@version=5
strategy("Mean Reversion Trading Bot v6", 
         shorttitle="MR Bot", 
         overlay=true, 
         initial_capital=10000,
         default_qty_type=strategy.percent_of_equity,
         default_qty_value=2,
         calc_on_every_tick=false,  // Add this line
         calc_on_order_fills=false) // Add this line
```

## 🎯 What You Should See

### On the Chart:
- **Blue lines**: Bollinger Bands (upper and lower)
- **Green line**: Short EMA (20 period)
- **Red line**: Long EMA (100 period)
- **Green triangles**: Buy signals
- **Red triangles**: Sell signals
- **Orange crosses**: Exit signals

### In Strategy Tester:
- **Net Profit**: Total profit/loss
- **Total Trades**: Number of trades executed
- **Win Rate**: Percentage of winning trades
- **Profit Factor**: Ratio of gross profit to gross loss
- **Max Drawdown**: Largest peak-to-trough decline

### Performance Table (Top-Right):
- Real-time metrics updating with each bar
- Current RSI value
- Position status (Long/Short/Flat)

## 🔔 Setting Up Alerts for Automation

### 1. Create Alerts
1. Right-click on chart → "Add Alert"
2. Select "Mean Reversion Trading Bot v6"
3. Choose condition: "Long Entry Signal" or "Short Entry Signal"
4. Set message: Custom webhook payload

### 2. Webhook Message Format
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

### 3. Webhook URL Setup
- Point to your trading bot endpoint: `http://your-server.com/webhook`
- Or use services like:
  - **3Commas**: For crypto trading
  - **TradingView Paper Trading**: For testing
  - **Custom webhook server**: Using our Docker setup

## 🤖 Automation Options

### Option 1: TradingView Alerts + Webhook
```bash
# Start webhook server
docker-compose up webhook-server

# Endpoint: http://localhost:8080/webhook
# Receives TradingView alerts and executes trades
```

### Option 2: Direct Broker Integration
- **Interactive Brokers**: Via TWS API
- **Binance**: Via REST/WebSocket API
- **Alpaca**: Via REST API
- **MetaTrader**: Via Expert Advisors

### Option 3: Third-Party Services
- **3Commas**: Crypto trading automation
- **TradingView Paper Trading**: Risk-free testing
- **Autoview**: Chrome extension for automation

## 📊 Performance Optimization

### Best Timeframes by Market:
- **Crypto**: 1h, 4h (high volatility)
- **Forex**: 1h, 4h (good for mean reversion)
- **Stocks**: 1h, 1d (less noise)

### Parameter Tuning:
- **High volatility**: Increase BB multiplier to 2.5
- **Low volatility**: Decrease BB multiplier to 1.5
- **Trending markets**: Tighten RSI levels (35/65)
- **Ranging markets**: Widen RSI levels (25/75)

## 🚨 Common Issues & Solutions

### Issue: Strategy not executing trades
**Solution**: Check if:
- Market is open (use crypto for 24/7)
- Sufficient capital available
- Risk management limits not exceeded

### Issue: Too many/few signals
**Solution**: Adjust parameters:
- **More signals**: Lower RSI thresholds (25/75)
- **Fewer signals**: Higher RSI thresholds (35/65)

### Issue: Poor performance
**Solution**: 
- Test different timeframes
- Adjust Bollinger Band periods
- Enable/disable volume filter

## 📈 Expected Results

### Good Performance Indicators:
- **Win Rate**: 60-75%
- **Profit Factor**: 1.5-2.5+
- **Max Drawdown**: <15%
- **Sharpe Ratio**: >1.0

### Red Flags:
- **Win Rate**: <50%
- **Profit Factor**: <1.2
- **Max Drawdown**: >25%
- **Too many trades**: >10 per day

## 🔄 Next Steps After Setup

1. **Paper trade** for 1-2 weeks
2. **Optimize parameters** based on results
3. **Set up alerts** for automation
4. **Connect to broker** for live trading
5. **Monitor performance** continuously
