#!/usr/bin/env python3
"""
Simple Webhook Server for TradingView Alerts
No external dependencies required - uses only Python standard library
"""

import http.server
import socketserver
import json
import urllib.parse
from datetime import datetime
import threading
import time

class TradingWebhookHandler(http.server.BaseHTTPRequestHandler):
    """Simple webhook handler for TradingView alerts"""
    
    def do_POST(self):
        """Handle POST requests from TradingView"""
        try:
            # Get content length
            content_length = int(self.headers.get('Content-Length', 0))
            
            # Read the POST data
            post_data = self.rfile.read(content_length)
            
            # Try to parse as JSON, fallback to text
            try:
                data = json.loads(post_data.decode('utf-8'))
                message_type = "JSON"
            except:
                data = post_data.decode('utf-8')
                message_type = "TEXT"
            
            # Log the received signal
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n{'='*60}")
            print(f"🚨 TRADING SIGNAL RECEIVED ({message_type})")
            print(f"⏰ Time: {timestamp}")
            print(f"📊 Data: {data}")
            print(f"{'='*60}")
            
            # Process the signal
            self.process_trading_signal(data)
            
            # Send response
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            response = {
                'status': 'received',
                'timestamp': timestamp,
                'message': 'Signal processed successfully'
            }
            
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        except Exception as e:
            print(f"❌ Error processing webhook: {e}")
            self.send_response(500)
            self.end_headers()
    
    def do_GET(self):
        """Handle GET requests for status"""
        if self.path == '/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            status = {
                'status': 'running',
                'timestamp': datetime.now().isoformat(),
                'endpoint': '/webhook',
                'method': 'POST'
            }
            
            self.wfile.write(json.dumps(status).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
    
    def process_trading_signal(self, data):
        """Process the trading signal (customize this for your needs)"""
        
        # Extract signal information
        if isinstance(data, dict):
            action = data.get('action', 'unknown')
            symbol = data.get('symbol', 'unknown')
            price = data.get('price', 'unknown')
        else:
            # Parse text message
            action = 'BUY' if 'BUY' in str(data).upper() else 'SELL' if 'SELL' in str(data).upper() else 'unknown'
            symbol = 'BTC/USD'  # Default for our strategy
            price = 'market'
        
        print(f"📈 Processing {action} signal for {symbol} at {price}")
        
        # Here you would integrate with your broker's API
        # For now, we'll just log the signal
        
        # Example integrations:
        if action.upper() == 'BUY':
            print(f"🟢 LONG ENTRY: {symbol} at {price}")
            # self.execute_long_trade(symbol, price)
        elif action.upper() == 'SELL':
            print(f"🔴 SHORT ENTRY: {symbol} at {price}")
            # self.execute_short_trade(symbol, price)
        
        # Log to file for record keeping
        self.log_signal_to_file(action, symbol, price, data)
    
    def log_signal_to_file(self, action, symbol, price, raw_data):
        """Log trading signals to file"""
        try:
            with open('trading_signals.log', 'a') as f:
                timestamp = datetime.now().isoformat()
                log_entry = {
                    'timestamp': timestamp,
                    'action': action,
                    'symbol': symbol,
                    'price': price,
                    'raw_data': raw_data
                }
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            print(f"⚠️ Error logging signal: {e}")
    
    def log_message(self, format, *args):
        """Override to reduce server logs"""
        pass

def start_webhook_server(port=5000):
    """Start the webhook server"""
    
    print(f"🚀 Starting TradingView Webhook Server...")
    print(f"📡 Webhook endpoint: http://localhost:{port}/webhook")
    print(f"📊 Status endpoint: http://localhost:{port}/status")
    print(f"📝 Signals will be logged to: trading_signals.log")
    print(f"{'='*60}")
    print(f"🎯 Ready to receive TradingView alerts!")
    print(f"{'='*60}")
    
    with socketserver.TCPServer(("", port), TradingWebhookHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print(f"\n🛑 Webhook server stopped")

if __name__ == "__main__":
    # Start the server
    start_webhook_server(5000)
