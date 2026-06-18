import json
import time
import websocket
from PyQt6.QtCore import QThread, pyqtSignal

class BybitWSThread(QThread):
    # 当有价格更新时抛出此信号，附带最新的价格字典
    price_updated = pyqtSignal(dict)
    connection_error = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.url = "wss://stream.bybit.com/v5/public/linear"
        self.ws = None
        self.running = True
        self.prices = {}

    def run(self):
        while self.running:
            try:
                self.ws = websocket.WebSocketApp(
                    self.url,
                    on_open=self.on_open,
                    on_message=self.on_message,
                    on_error=self.on_error,
                    on_close=self.on_close,
                )
                self.ws.run_forever()
            except Exception as e:
                self.connection_error.emit(str(e))
                time.sleep(5)  # reconnect delay
            
            if self.running:
                time.sleep(3) # Wait before auto reconnect

    def on_open(self, ws):
        # 订阅行情流 (Tickers)
        sub_msg = {
            "op": "subscribe",
            "args": [
                "tickers.BTCUSDT",
                "tickers.ETHUSDT"
            ]
        }
        ws.send(json.dumps(sub_msg))

    def on_message(self, ws, message):
        try:
            data = json.loads(message)
            # 过滤提取实时的 LastPrice
            if "topic" in data and data["topic"].startswith("tickers."):
                symbol = data.get("data", {}).get("symbol")
                last_price = data.get("data", {}).get("lastPrice")
                
                if symbol and last_price:
                    self.prices[symbol] = str(last_price)
                    self.price_updated.emit(self.prices.copy())
        except Exception:
            pass

    def on_error(self, ws, error):
        self.connection_error.emit(str(error))

    def on_close(self, ws, close_status_code, close_msg):
        pass

    def stop(self):
        self.running = False
        if self.ws:
            self.ws.close()
        self.quit()
        self.wait()
