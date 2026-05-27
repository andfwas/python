from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest, LimitOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce, QueryOrderStatus
from alpaca.data.live import StockDataStream
from alpaca.data import StockHistoricalDataClient, StockTradesRequest
from datetime import datetime

stock_stream = StockDataStream("PKPISWJGSUVL4PV6ZVRI", "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x")

async def handle_trade(data):
    print(data.timestamp.strftime("%Y-%m-%d %H:%M:%S"), "- "+data.symbol, "\t$"+str(data.price))

stock_stream.subscribe_trades(handle_trade, "TSLA", "PLTR", "AAPL", "NDVA")

stock_stream.run()

trading_client = TradingClient("PKPISWJGSUVL4PV6ZVRI", "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x")
# positions = trading_client.get_all_positions()
# print(positions)
# print(trading_client.get_account().account_number)
# print(trading_client.get_account().buying_power)

# data_client = StockHistoricalDataClient("PKPISWJGSUVL4PV6ZVRI", "EXYG5ODch1GmXHrQSAeP5XuhNhQW9J0Mvlfjs57x")
# request_params = StockTradesRequest(
#     symbol_or_symbols="AAPL",
#     start=datetime(2025, 6, 9, 14, 30),
#     end=datetime(2025, 6, 9, 14, 45)
# )

def limit_buy():
    limit_order_data = LimitOrderRequest(
        symbol="SPY",
        qty=1,
        side=OrderSide.BUY,
        time_in_force=TimeInForce.DAY,
        limit_price=599.00
    )
    limit_order = trading_client.submit_order(limit_order_data)
    print(limit_order)
    
def limit_sell():
    limit_order_data = LimitOrderRequest(
        symbol="SPY",
        qty=1,
        side=OrderSide.SELL,
        time_in_force=TimeInForce.DAY,
        limit_price=675.00
    )
    limit_order = trading_client.submit_order(limit_order_data)
    print(limit_order)

def buy():
    market_order_data = MarketOrderRequest(
        symbol="SPY",
        # qyt=1,
        notional="19.57",
        side=OrderSide.SELL,
        time_in_force=TimeInForce.DAY
    )
    market_order = trading_client.submit_order(market_order_data)
    print(market_order)

# buy()
# limit_buy()
# limit_sell()

request_params = GetOrdersRequest(
    status=QueryOrderStatus.OPEN
)

def cancel_order(order):
    print(order.id, "TRYING TO CANCEL")
    trading_client.cancel_order_by_id(order.id)
    print("ORDER CANCELED", order.submitted_at.strftime("%Y-%m-%d %H:%M"), order.id, order.symbol, order.qty, order.notional, sep=" -\t")


# def get_open_orders():
#     orders = trading_client.get_orders(request_params)
#     for order in orders:
#         # print(order.submitted_at.strftime("%Y-%m-%d %H:%M"), order.id, order.symbol, order.qty, "qty type: ", type(order.qty), order.notional, "notional type: ", type(order.notional), sep=" -\t")
#         # print(type(order.qty) == str)
#         # print(type(order.notional) == NoneType)
#         # type(order.notional)
#         if type(order.qty) != str:
#             cancel_order(order)
#             # print(order.id, "HEY BRUH!")
#         else:
#             print("didnt cancel order by order id:", order.id)

def print_all_orders(orders):
    for order in orders:
        print(order.id)
        
# my_orders = trading_client.get_orders(request_params)
# print_all_orders(my_orders)

def cancel_all_orders(orders):
    for order in orders:
        trading_client.cancel_order_by_id(order.id)

# cancel_all_orders(my_orders)

# my_orders = trading_client.get_orders(request_params)
# print_all_orders(my_orders)
