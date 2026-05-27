import numpy as np
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest, LimitOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce, QueryOrderStatus
from alpaca.data.live import StockDataStream, CryptoDataStream
from alpaca.data.models.trades import Trade

trading_client = TradingClient("PKPISWJGSUVL4PV6ZVRI", "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x")

request_params = GetOrdersRequest(
    status=QueryOrderStatus.OPEN
)

stock_stream = StockDataStream("PKPISWJGSUVL4PV6ZVRI", "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x")
crypto_stream = CryptoDataStream(
    "PKPISWJGSUVL4PV6ZVRI",
    "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x",
    raw_data=False,
    feed="us"
)

async def handle_trade(data):
    print(data)

stock_stream.subscribe_trades(handle_trade, "PLTR")

# trade = Trade("BTC")

crypto_stream.subscribe_trades(handle_trade, "BTC/USD")

# stock_stream.run()
crypto_stream.run()

# orders = trading_client.get_orders(request_params)

# positions = trading_client.get_all_positions()

# for order in orders:
#     trading_client.cancel_order_by_id(order.id)

# orders = trading_client.get_orders(request_params)

# limit_order_data = LimitOrderRequest(
#     symbol="SPY",
#     qty=1,
#     side=OrderSide.SELL,
#     time_in_force=TimeInForce.DAY,
#     limit_price=675.00
# )

# limit_order = trading_client.submit_order(limit_order_data)
# print(limit_order)

# market_order_data = MarketOrderRequest(
#     symbol="SPY",
#     # qyt=1,
#     notional="2000.00",
#     side=OrderSide.BUY,
#     time_in_force=TimeInForce.DAY
# )

# market_order = trading_client.submit_order(market_order_data)
# print(market_order)


# from alpaca.data import StockHistoricalDataClient, StockTradesRequest
# from datetime import datetime

# print(trading_client.get_account().account_number)
# print(trading_client.get_account().buying_power)

# data_client = StockHistoricalDataClient("PKPISWJGSUVL4PV6ZVRI", "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x")
# request_params = StockTradesRequest(
#     symbol_or_symbols="AAPL",
#     start=datetime(2025, 6, 9, 14, 30),
#     end=datetime(2025, 6, 9, 14, 45)
# )

# trades = data_client.get_stock_trades(request_params)

# for trades in trades.data 




