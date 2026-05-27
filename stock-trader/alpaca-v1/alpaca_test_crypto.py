import numpy as np
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest, LimitOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce, QueryOrderStatus
from alpaca.data.live import StockDataStream, CryptoDataStream
from alpaca.data.models.trades import Trade
from collections import deque
from datetime import datetime

short_window = 20
long_window = 50
close_prices = deque(maxlen=long_window)

async def on_crypto_bar(data):
    close_price = data.close
    # close_prices.append(close_price)

    print(data)


crypto_stream = CryptoDataStream(
    "PKPISWJGSUVL4PV6ZVRI",
    "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x",
    raw_data=False,
    feed="us"
)

async def handle_bars(data):
    # close_price=data.close
    # name=data.
    # close_prices.append(close_price)
    lsr = len(str(data.open))
    spacer = " \t" if lsr > 8 else ("  \t" if lsr > 6 else "   \t\t")
    print(
        data.timestamp.strftime("%Y-%m-%d %H:%M:"+str(datetime.now().second))+" UTC", 
        "- "+data.symbol, 
        spacer+"Open: $"+str(round(data.open, 2)),
        spacer+"High: $"+str(round(data.high, 2)),
        spacer+"Low: $"+str(round(data.low, 2)),
        spacer+"Close: $"+str(round(data.close, 2)))
    # print("     $"+str(data.close))

crypto_stream.subscribe_bars(handle_bars, "BTC/USD", "LINK/USD", "MKR/USD", "ETH/USD")

crypto_stream.run()

