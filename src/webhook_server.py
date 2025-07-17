#!/usr/bin/env python3
"""
TradingView Webhook Server
Receives alerts from TradingView and executes trades automatically
"""

from flask import Flask, request, jsonify
import json
import logging
from datetime import datetime
import hmac
import hashlib
import os
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
WEBHOOK_SECRET = os.getenv('TRADINGVIEW_WEBHOOK_SECRET', 'your_secret_key_here')
ENABLE_TRADING = os.getenv('ENABLE_LIVE_TRADING', 'false').lower() == 'true'

class TradingBot:
    """Simple trading bot that receives TradingView signals"""
    
    def __init__(self):
        self.positions = {}
        self.trades = []
        self.capital = 10000
        self.max_risk_per_trade = 0.02  # 2%
        
    def process_signal(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming trading signal from TradingView"""
        try:
            action = signal.get('action', '').lower()
            symbol = signal.get('symbol', '')
            price = float(signal.get('price', 0))
            timestamp = signal.get('timestamp', datetime.now().isoformat())
            
            logger.info(f"Processing signal: {action} {symbol} at {price}")
            
            if action in ['buy', 'long']:
                return self.execute_long_entry(symbol, price, signal)
            elif action in ['sell', 'short']:
                return self.execute_short_entry(symbol, price, signal)
            elif action in ['close', 'exit']:
                return self.execute_exit(symbol, price, signal)
            else:
                return {'status': 'error', 'message': f'Unknown action: {action}'}
                
        except Exception as e:
            logger.error(f"Error processing signal: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def execute_long_entry(self, symbol: str, price: float, signal: Dict) -> Dict:
        """Execute long position entry"""
        if symbol in self.positions:
            return {'status': 'ignored', 'message': 'Position already exists'}
        
        # Calculate position size based on risk
        risk_amount = self.capital * self.max_risk_per_trade
        stop_loss_distance = price * 0.02  # 2% stop loss
        quantity = risk_amount / stop_loss_distance
        
        # Create position
        position = {
            'symbol': symbol,
            'side': 'long',
            'entry_price': price,
            'quantity': quantity,
            'entry_time': datetime.now().isoformat(),
            'stop_loss': price * 0.98,  # 2% below entry
            'take_profit': price * 1.04,  # 4% above entry
            'status': 'open'
        }
        
        self.positions[symbol] = position
        
        # Log trade
        trade_log = {
            'action': 'LONG_ENTRY',
            'symbol': symbol,
            'price': price,
            'quantity': quantity,
            'timestamp': datetime.now().isoformat(),
            'signal_data': signal
        }
        self.trades.append(trade_log)
        
        logger.info(f"Long entry executed: {symbol} at {price}, quantity: {quantity:.4f}")
        
        if ENABLE_TRADING:
            # Here you would integrate with your broker's API
            # Example: binance_client.create_order(...)
            pass
        
        return {
            'status': 'success',
            'action': 'long_entry',
            'symbol': symbol,
            'price': price,
            'quantity': quantity,
            'stop_loss': position['stop_loss'],
            'take_profit': position['take_profit']
        }
    
    def execute_short_entry(self, symbol: str, price: float, signal: Dict) -> Dict:
        """Execute short position entry"""
        if symbol in self.positions:
            return {'status': 'ignored', 'message': 'Position already exists'}
        
        # Calculate position size based on risk
        risk_amount = self.capital * self.max_risk_per_trade
        stop_loss_distance = price * 0.02  # 2% stop loss
        quantity = risk_amount / stop_loss_distance
        
        # Create position
        position = {
            'symbol': symbol,
            'side': 'short',
            'entry_price': price,
            'quantity': quantity,
            'entry_time': datetime.now().isoformat(),
            'stop_loss': price * 1.02,  # 2% above entry
            'take_profit': price * 0.96,  # 4% below entry
            'status': 'open'
        }
        
        self.positions[symbol] = position
        
        # Log trade
        trade_log = {
            'action': 'SHORT_ENTRY',
            'symbol': symbol,
            'price': price,
            'quantity': quantity,
            'timestamp': datetime.now().isoformat(),
            'signal_data': signal
        }
        self.trades.append(trade_log)
        
        logger.info(f"Short entry executed: {symbol} at {price}, quantity: {quantity:.4f}")
        
        if ENABLE_TRADING:
            # Here you would integrate with your broker's API
            pass
        
        return {
            'status': 'success',
            'action': 'short_entry',
            'symbol': symbol,
            'price': price,
            'quantity': quantity,
            'stop_loss': position['stop_loss'],
            'take_profit': position['take_profit']
        }
    
    def execute_exit(self, symbol: str, price: float, signal: Dict) -> Dict:
        """Execute position exit"""
        if symbol not in self.positions:
            return {'status': 'ignored', 'message': 'No position to close'}
        
        position = self.positions[symbol]
        
        # Calculate P&L
        if position['side'] == 'long':
            pnl = (price - position['entry_price']) * position['quantity']
        else:
            pnl = (position['entry_price'] - price) * position['quantity']
        
        # Update capital
        self.capital += pnl
        
        # Log trade
        trade_log = {
            'action': 'EXIT',
            'symbol': symbol,
            'entry_price': position['entry_price'],
            'exit_price': price,
            'quantity': position['quantity'],
            'pnl': pnl,
            'side': position['side'],
            'timestamp': datetime.now().isoformat(),
            'signal_data': signal
        }
        self.trades.append(trade_log)
        
        # Remove position
        del self.positions[symbol]
        
        logger.info(f"Position closed: {symbol} at {price}, P&L: {pnl:.2f}")
        
        if ENABLE_TRADING:
            # Here you would integrate with your broker's API
            pass
        
        return {
            'status': 'success',
            'action': 'exit',
            'symbol': symbol,
            'exit_price': price,
            'pnl': pnl,
            'new_capital': self.capital
        }

# Initialize trading bot
trading_bot = TradingBot()

def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """Verify webhook signature for security"""
    if not signature:
        return False
    
    expected_signature = hmac.new(
        WEBHOOK_SECRET.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(signature, expected_signature)

@app.route('/webhook', methods=['POST'])
def webhook():
    """Main webhook endpoint for TradingView alerts"""
    try:
        # Get raw payload
        payload = request.get_data()
        signature = request.headers.get('X-Signature', '')
        
        # Verify signature (optional but recommended)
        if WEBHOOK_SECRET != 'your_secret_key_here':
            if not verify_webhook_signature(payload, signature):
                logger.warning("Invalid webhook signature")
                return jsonify({'error': 'Invalid signature'}), 401
        
        # Parse JSON payload
        try:
            data = json.loads(payload.decode('utf-8'))
        except json.JSONDecodeError:
            # Handle simple text alerts
            data = {'message': payload.decode('utf-8')}
        
        logger.info(f"Received webhook: {data}")
        
        # Process the signal
        result = trading_bot.process_signal(data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/status', methods=['GET'])
def status():
    """Get current bot status"""
    return jsonify({
        'status': 'running',
        'capital': trading_bot.capital,
        'positions': trading_bot.positions,
        'total_trades': len(trading_bot.trades),
        'live_trading': ENABLE_TRADING
    })

@app.route('/trades', methods=['GET'])
def get_trades():
    """Get trade history"""
    return jsonify({
        'trades': trading_bot.trades[-50:],  # Last 50 trades
        'total_trades': len(trading_bot.trades)
    })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    logger.info("Starting TradingView Webhook Server...")
    logger.info(f"Live trading: {'ENABLED' if ENABLE_TRADING else 'DISABLED (Paper Trading)'}")
    
    # Run the server
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 8080)),
        debug=os.getenv('DEBUG', 'false').lower() == 'true'
    )
