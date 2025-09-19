import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

symbol = input("Enter a stock symbol (e.g. AAPL, MSFT, TSLA): ").upper()
data = yf.download(symbol, start="2024-01-01", end="2025-01-01")

#  طباعة أسماء الأعمدة للتأكد
print("Columns from yfinance:", list(data.columns))

# نختار العمود الصحيح للسعر (Close أو Adj Close)
price_col = "Close"
if "Close" not in data.columns and "Adj Close" in data.columns:
    price_col = "Adj Close"

data["SMA20"] = data[price_col].rolling(window=20).mean()
data["SMA50"] = data[price_col].rolling(window=50).mean()

data["signal"] = 0
data.loc[data["SMA20"] > data["SMA50"], "signal"] = 1
data.loc[data["SMA20"] < data["SMA50"], "signal"] = -1

data["Daily Return"] = data[price_col].pct_change()
data["Strategy Return"] = data["Daily Return"] * data["signal"].shift(1)
total_return = data["Strategy Return"].cumsum().iloc[-1]
print(f"Total Strategy Return for {symbol}: {total_return:.2%}")

#رسم آمن حتى لو تغير اسم العمود 
plt.figure(figsize=(14, 6))
plt.plot(data[price_col], label="Close Price", color="blue")
plt.plot(data["SMA20"], label="SMA20", color="green")
plt.plot(data["SMA50"], label="SMA50", color="red")

# نقاط شراء وبيع
# ✅ نقاط شراء
buy_mask = data["signal"] == 1
plt.scatter(
    data.index[buy_mask],
    data[price_col][buy_mask],
    label="Buy Signal",
    marker="^",
    color="purple"
)

# ✅ نقاط بيع
sell_mask = data["signal"] == -1
plt.scatter(
    data.index[sell_mask],
    data[price_col][sell_mask],
    label="Sell Signal",
    marker="v",
    color="orange"
)

plt.title(f"{symbol} Moving Average Strategy")
plt.xlabel("Date")
plt.ylabel("Price")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()