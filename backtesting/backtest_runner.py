#!/usr/bin/env python3
"""
Mean Reversion Strategy Backtesting Framework
Comprehensive backtesting system for the Pine Script mean reversion strategy
"""

import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import json
import argparse
import logging
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MeanReversionBacktester:
    """
    Comprehensive backtesting framework for mean reversion strategy
    """
    
    def __init__(self, config_path: str = "config/strategy_config.json"):
        """Initialize backtester with configuration"""
        self.config = self.load_config(config_path)
        self.results = {}
        self.trades = []
        self.equity_curve = []
        
    def load_config(self, config_path: str) -> Dict:
        """Load strategy configuration"""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except FileNotFoundError:
            logger.warning(f"Config file not found, using default parameters")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Default strategy configuration"""
        return {
            "rsi_length": 14,
            "rsi_oversold": 30,
            "rsi_overbought": 70,
            "rsi_neutral_low": 45,
            "rsi_neutral_high": 55,
            "bb_length": 20,
            "bb_multiplier": 2.0,
            "ema_short": 20,
            "ema_long": 100,
            "atr_length": 14,
            "atr_mult_sl": 1.5,
            "atr_mult_tp": 2.0,
            "max_risk_per_trade": 2.0,
            "max_drawdown": 20.0,
            "profit_target_pct": 3.0,
            "initial_capital": 10000,
            "commission": 0.001
        }
    
    def fetch_data(self, symbol: str, period: str = "2y", interval: str = "1h") -> pd.DataFrame:
        """Fetch historical data from Yahoo Finance"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                raise ValueError(f"No data found for symbol {symbol}")
            
            logger.info(f"Fetched {len(data)} data points for {symbol}")
            return data
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            raise
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators"""
        df = data.copy()
        
        # RSI
        df['rsi'] = self.calculate_rsi(df['Close'], self.config['rsi_length'])
        
        # Bollinger Bands
        bb_data = self.calculate_bollinger_bands(
            df['Close'], 
            self.config['bb_length'], 
            self.config['bb_multiplier']
        )
        df['bb_upper'] = bb_data['upper']
        df['bb_middle'] = bb_data['middle']
        df['bb_lower'] = bb_data['lower']
        
        # EMAs
        df['ema_short'] = df['Close'].ewm(span=self.config['ema_short']).mean()
        df['ema_long'] = df['Close'].ewm(span=self.config['ema_long']).mean()
        
        # ATR
        df['atr'] = self.calculate_atr(df, self.config['atr_length'])
        
        # Volume MA
        df['volume_ma'] = df['Volume'].rolling(window=20).mean()
        
        # Trend detection
        df['uptrend'] = (df['Close'] > df['ema_long']) & (df['ema_short'] > df['ema_long'])
        df['downtrend'] = (df['Close'] < df['ema_long']) & (df['ema_short'] < df['ema_long'])
        df['sideways'] = ~df['uptrend'] & ~df['downtrend']
        
        return df
    
    def calculate_rsi(self, prices: pd.Series, period: int) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_bollinger_bands(self, prices: pd.Series, period: int, std_dev: float) -> Dict:
        """Calculate Bollinger Bands"""
        middle = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        
        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }
    
    def calculate_atr(self, data: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Average True Range"""
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals based on strategy rules"""
        df = data.copy()
        
        # Long entry conditions
        df['long_rsi_condition'] = df['rsi'] < self.config['rsi_oversold']
        df['long_bb_condition'] = df['Close'] <= df['bb_lower']
        df['long_trend_condition'] = df['uptrend'] | df['sideways']
        df['long_volume_condition'] = df['Volume'] > df['volume_ma']
        
        df['long_entry'] = (
            df['long_rsi_condition'] & 
            df['long_bb_condition'] & 
            df['long_trend_condition'] & 
            df['long_volume_condition']
        )
        
        # Short entry conditions
        df['short_rsi_condition'] = df['rsi'] > self.config['rsi_overbought']
        df['short_bb_condition'] = df['Close'] >= df['bb_upper']
        df['short_trend_condition'] = df['downtrend'] | df['sideways']
        df['short_volume_condition'] = df['Volume'] > df['volume_ma']
        
        df['short_entry'] = (
            df['short_rsi_condition'] & 
            df['short_bb_condition'] & 
            df['short_trend_condition'] & 
            df['short_volume_condition']
        )
        
        # Exit conditions
        df['long_rsi_exit'] = (df['rsi'] >= self.config['rsi_neutral_low']) & (df['rsi'] <= self.config['rsi_neutral_high'])
        df['long_bb_exit'] = df['Close'] >= df['bb_middle']
        df['long_exit'] = df['long_rsi_exit'] | df['long_bb_exit']
        
        df['short_rsi_exit'] = (df['rsi'] >= self.config['rsi_neutral_low']) & (df['rsi'] <= self.config['rsi_neutral_high'])
        df['short_bb_exit'] = df['Close'] <= df['bb_middle']
        df['short_exit'] = df['short_rsi_exit'] | df['short_bb_exit']
        
        return df
    
    def simulate_trades(self, data: pd.DataFrame) -> Tuple[List[Dict], List[float]]:
        """Simulate trading based on signals"""
        trades = []
        equity_curve = [self.config['initial_capital']]
        current_equity = self.config['initial_capital']
        position = None
        
        for i in range(1, len(data)):
            current_bar = data.iloc[i]
            prev_bar = data.iloc[i-1]
            
            # Check for exits first
            if position is not None:
                exit_triggered = False
                exit_reason = ""
                
                if position['type'] == 'long':
                    # Long exit conditions
                    if current_bar['long_exit']:
                        exit_triggered = True
                        exit_reason = "Signal Exit"
                    elif current_bar['Close'] <= position['stop_loss']:
                        exit_triggered = True
                        exit_reason = "Stop Loss"
                    elif current_bar['Close'] >= position['take_profit']:
                        exit_triggered = True
                        exit_reason = "Take Profit"
                
                elif position['type'] == 'short':
                    # Short exit conditions
                    if current_bar['short_exit']:
                        exit_triggered = True
                        exit_reason = "Signal Exit"
                    elif current_bar['Close'] >= position['stop_loss']:
                        exit_triggered = True
                        exit_reason = "Stop Loss"
                    elif current_bar['Close'] <= position['take_profit']:
                        exit_triggered = True
                        exit_reason = "Take Profit"
                
                if exit_triggered:
                    # Close position
                    exit_price = current_bar['Close']
                    
                    if position['type'] == 'long':
                        pnl = (exit_price - position['entry_price']) * position['quantity']
                    else:
                        pnl = (position['entry_price'] - exit_price) * position['quantity']
                    
                    # Apply commission
                    commission = exit_price * position['quantity'] * self.config['commission']
                    pnl -= commission
                    
                    current_equity += pnl
                    
                    # Record trade
                    trade = {
                        'entry_time': position['entry_time'],
                        'exit_time': current_bar.name,
                        'type': position['type'],
                        'entry_price': position['entry_price'],
                        'exit_price': exit_price,
                        'quantity': position['quantity'],
                        'pnl': pnl,
                        'return_pct': (pnl / (position['entry_price'] * position['quantity'])) * 100,
                        'exit_reason': exit_reason
                    }
                    trades.append(trade)
                    position = None
            
            # Check for new entries
            if position is None:
                if current_bar['long_entry']:
                    # Calculate position size
                    risk_amount = current_equity * (self.config['max_risk_per_trade'] / 100)
                    atr_risk = current_bar['atr'] * self.config['atr_mult_sl']
                    quantity = risk_amount / atr_risk
                    
                    # Ensure we don't exceed available capital
                    max_quantity = (current_equity * 0.95) / current_bar['Close']
                    quantity = min(quantity, max_quantity)
                    
                    if quantity > 0:
                        position = {
                            'type': 'long',
                            'entry_time': current_bar.name,
                            'entry_price': current_bar['Close'],
                            'quantity': quantity,
                            'stop_loss': current_bar['Close'] - (current_bar['atr'] * self.config['atr_mult_sl']),
                            'take_profit': current_bar['Close'] + (current_bar['atr'] * self.config['atr_mult_tp'])
                        }
                        
                        # Apply entry commission
                        commission = current_bar['Close'] * quantity * self.config['commission']
                        current_equity -= commission
                
                elif current_bar['short_entry']:
                    # Calculate position size
                    risk_amount = current_equity * (self.config['max_risk_per_trade'] / 100)
                    atr_risk = current_bar['atr'] * self.config['atr_mult_sl']
                    quantity = risk_amount / atr_risk
                    
                    # Ensure we don't exceed available capital
                    max_quantity = (current_equity * 0.95) / current_bar['Close']
                    quantity = min(quantity, max_quantity)
                    
                    if quantity > 0:
                        position = {
                            'type': 'short',
                            'entry_time': current_bar.name,
                            'entry_price': current_bar['Close'],
                            'quantity': quantity,
                            'stop_loss': current_bar['Close'] + (current_bar['atr'] * self.config['atr_mult_sl']),
                            'take_profit': current_bar['Close'] - (current_bar['atr'] * self.config['atr_mult_tp'])
                        }
                        
                        # Apply entry commission
                        commission = current_bar['Close'] * quantity * self.config['commission']
                        current_equity -= commission
            
            equity_curve.append(current_equity)
        
        return trades, equity_curve
    
    def calculate_performance_metrics(self, trades: List[Dict], equity_curve: List[float]) -> Dict:
        """Calculate comprehensive performance metrics"""
        if not trades:
            return {"error": "No trades executed"}
        
        # Basic metrics
        total_trades = len(trades)
        winning_trades = len([t for t in trades if t['pnl'] > 0])
        losing_trades = len([t for t in trades if t['pnl'] < 0])
        
        win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
        
        # P&L metrics
        total_pnl = sum([t['pnl'] for t in trades])
        gross_profit = sum([t['pnl'] for t in trades if t['pnl'] > 0])
        gross_loss = sum([t['pnl'] for t in trades if t['pnl'] < 0])
        
        profit_factor = abs(gross_profit / gross_loss) if gross_loss != 0 else float('inf')
        
        # Return metrics
        initial_capital = self.config['initial_capital']
        final_capital = equity_curve[-1]
        total_return = ((final_capital - initial_capital) / initial_capital) * 100
        
        # Drawdown calculation
        peak = initial_capital
        max_drawdown = 0
        drawdown_series = []
        
        for equity in equity_curve:
            if equity > peak:
                peak = equity
            drawdown = ((peak - equity) / peak) * 100
            drawdown_series.append(drawdown)
            max_drawdown = max(max_drawdown, drawdown)
        
        # Sharpe ratio (simplified)
        returns = pd.Series(equity_curve).pct_change().dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        # Average trade metrics
        avg_win = gross_profit / winning_trades if winning_trades > 0 else 0
        avg_loss = gross_loss / losing_trades if losing_trades > 0 else 0
        
        return {
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "win_rate": win_rate,
            "total_pnl": total_pnl,
            "gross_profit": gross_profit,
            "gross_loss": gross_loss,
            "profit_factor": profit_factor,
            "total_return": total_return,
            "max_drawdown": max_drawdown,
            "sharpe_ratio": sharpe_ratio,
            "avg_win": avg_win,
            "avg_loss": avg_loss,
            "initial_capital": initial_capital,
            "final_capital": final_capital
        }
    
    def run_backtest(self, symbol: str, period: str = "2y", interval: str = "1h") -> Dict:
        """Run complete backtest"""
        logger.info(f"Starting backtest for {symbol}")
        
        # Fetch data
        data = self.fetch_data(symbol, period, interval)
        
        # Calculate indicators
        data = self.calculate_indicators(data)
        
        # Generate signals
        data = self.generate_signals(data)
        
        # Simulate trades
        trades, equity_curve = self.simulate_trades(data)
        
        # Calculate performance metrics
        metrics = self.calculate_performance_metrics(trades, equity_curve)
        
        # Store results
        self.results = {
            "symbol": symbol,
            "period": period,
            "interval": interval,
            "config": self.config,
            "metrics": metrics,
            "trades": trades,
            "equity_curve": equity_curve,
            "data": data
        }
        
        logger.info(f"Backtest completed for {symbol}")
        return self.results
    
    def save_results(self, filename: str = None):
        """Save backtest results to file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results/backtest_{self.results['symbol']}_{timestamp}.json"
        
        # Prepare data for JSON serialization
        results_copy = self.results.copy()
        results_copy['data'] = results_copy['data'].to_dict()
        
        with open(filename, 'w') as f:
            json.dump(results_copy, f, indent=2, default=str)
        
        logger.info(f"Results saved to {filename}")
    
    def plot_results(self):
        """Create comprehensive performance plots"""
        if not self.results:
            logger.error("No results to plot. Run backtest first.")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Equity curve
        axes[0, 0].plot(self.results['equity_curve'])
        axes[0, 0].set_title('Equity Curve')
        axes[0, 0].set_xlabel('Time')
        axes[0, 0].set_ylabel('Equity')
        axes[0, 0].grid(True)
        
        # Drawdown
        equity_series = pd.Series(self.results['equity_curve'])
        peak = equity_series.expanding().max()
        drawdown = (equity_series - peak) / peak * 100
        axes[0, 1].fill_between(range(len(drawdown)), drawdown, 0, alpha=0.3, color='red')
        axes[0, 1].set_title('Drawdown')
        axes[0, 1].set_xlabel('Time')
        axes[0, 1].set_ylabel('Drawdown (%)')
        axes[0, 1].grid(True)
        
        # Trade P&L distribution
        pnl_values = [trade['pnl'] for trade in self.results['trades']]
        axes[1, 0].hist(pnl_values, bins=30, alpha=0.7, edgecolor='black')
        axes[1, 0].set_title('Trade P&L Distribution')
        axes[1, 0].set_xlabel('P&L')
        axes[1, 0].set_ylabel('Frequency')
        axes[1, 0].grid(True)
        
        # Monthly returns
        equity_series = pd.Series(self.results['equity_curve'])
        monthly_returns = equity_series.resample('M').last().pct_change().dropna() * 100
        axes[1, 1].bar(range(len(monthly_returns)), monthly_returns, alpha=0.7)
        axes[1, 1].set_title('Monthly Returns')
        axes[1, 1].set_xlabel('Month')
        axes[1, 1].set_ylabel('Return (%)')
        axes[1, 1].grid(True)
        
        plt.tight_layout()
        plt.show()

def main():
    """Main function for command-line usage"""
    parser = argparse.ArgumentParser(description='Mean Reversion Strategy Backtester')
    parser.add_argument('--symbol', type=str, default='BTC-USD', help='Trading symbol')
    parser.add_argument('--period', type=str, default='2y', help='Data period')
    parser.add_argument('--interval', type=str, default='1h', help='Data interval')
    parser.add_argument('--config', type=str, default='config/strategy_config.json', help='Config file path')
    parser.add_argument('--save', action='store_true', help='Save results to file')
    parser.add_argument('--plot', action='store_true', help='Show performance plots')
    
    args = parser.parse_args()
    
    # Initialize backtester
    backtester = MeanReversionBacktester(args.config)
    
    # Run backtest
    results = backtester.run_backtest(args.symbol, args.period, args.interval)
    
    # Print results
    metrics = results['metrics']
    print("\n" + "="*50)
    print("BACKTEST RESULTS")
    print("="*50)
    print(f"Symbol: {results['symbol']}")
    print(f"Period: {results['period']}")
    print(f"Interval: {results['interval']}")
    print("-"*50)
    print(f"Total Trades: {metrics['total_trades']}")
    print(f"Win Rate: {metrics['win_rate']:.2f}%")
    print(f"Profit Factor: {metrics['profit_factor']:.2f}")
    print(f"Total Return: {metrics['total_return']:.2f}%")
    print(f"Max Drawdown: {metrics['max_drawdown']:.2f}%")
    print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
    print(f"Final Capital: ${metrics['final_capital']:.2f}")
    print("="*50)
    
    # Save results if requested
    if args.save:
        backtester.save_results()
    
    # Show plots if requested
    if args.plot:
        backtester.plot_results()

if __name__ == "__main__":
    main()
