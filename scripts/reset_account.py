import os
from alpaca_trade_api.rest import REST, APIError
from dotenv import load_dotenv

load_dotenv()

KEY_ID = os.getenv("APCA_API_KEY_ID")
SECRET_KEY = os.getenv("APCA_API_SECRET_KEY")
BASE_URL = os.getenv("APCA_API_BASE_URL")

print(f"🔑 KEY: {KEY_ID}")
print(f"🔐 SECRET: {SECRET_KEY}")
print(f"🌐 URL: {BASE_URL}")

api = REST(KEY_ID, SECRET_KEY, BASE_URL)

# Cancel all open orders
open_orders = api.list_orders(status='open')
for order in open_orders:
    print(f"❌ Cancelling order {order.id} for {order.symbol}")
    try:
        api.cancel_order(order.id)
    except Exception as e:
        print(f"⚠️  Failed to cancel order {order.id}: {e}")

# Close all open positions
positions = api.list_positions()
for position in positions:
    side = 'sell' if float(position.qty) > 0 else 'buy'
    print(f"🔻 Closing position in {position.symbol}")
    try:
        qty = abs(int(float(position.qty)))
        if qty > 0:
            api.submit_order(
                symbol=position.symbol,
                qty=qty,
                side=side,
                type='market',
                time_in_force='gtc'
            )
    except APIError as e:
        print(f"⚠️  Failed to close {position.symbol}: {e}")
