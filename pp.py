import streamlit as st
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from io import BytesIO


st.title("📊 Trading Strategy Backtest")

symbol = st.text_input("Enter Stock Symbol (e.g. AAPL, TSLA, MSFT)", "AAPL").upper()
start_date = st.date_input("Start Date", pd.to_datetime("2024-01-01"))
end_date   = st.date_input("End Date",   pd.to_datetime("2025-01-01"))

short_window = st.number_input("Short Window (SMA20)", min_value=5, max_value=100, value=20)
long_window  = st.number_input("Long Window (SMA50)",  min_value=10, max_value=200, value=50)


if st.button("Get Data"):
    data = yf.download(symbol, start=start_date, end=end_date)
    if data.empty:
        st.error("⚠ No data found for the given symbol and date range.")
    else:
        st.write("### Sample Data", data.head())

        
        data["SMA20"] = data["Close"].rolling(window=short_window).mean()
        data["SMA50"] = data["Close"].rolling(window=long_window).mean()

        data["signal"] = 0
        data.loc[data["SMA20"] > data["SMA50"], "signal"] = 1
        data.loc[data["SMA20"] < data["SMA50"], "signal"] = -1

        data["Daily Return"]    = data["Close"].pct_change()
        data["Strategy Return"] = data["Daily Return"] * data["signal"].shift(1)
        total_return = data["Strategy Return"].cumsum().iloc[-1]

        st.write(f"### Total Strategy Return: {total_return:.2%}")
        st.write("### Summary Statistics", data.describe())

        
        fig, ax = plt.subplots(figsize=(14, 7))
        ax.plot(data["Close"], label="Close Price", linewidth=1.2, color="blue")
        ax.plot(data["SMA20"], label=f"SMA {short_window}", linestyle="--", color="green")
        ax.plot(data["SMA50"], label=f"SMA {long_window}", linestyle="--", color="red")

        buy_mask  = data["signal"] == 1
        sell_mask = data["signal"] == -1

        ax.scatter(data.index[buy_mask],  data["Close"][buy_mask],
                   label="Buy",  marker="^", color="purple", s=80)
        ax.scatter(data.index[sell_mask], data["Close"][sell_mask],
                   label="Sell", marker="v", color="orange", s=80)

        ax.set_title(f"Trading Strategy for {symbol}")
        ax.set_xlabel("Date")
        ax.set_ylabel("Price (USD)")
        ax.grid(True, alpha=0.3)
        ax.legend()

        st.pyplot(fig)

       
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=300)
        st.download_button(
            label="⬇ Download Chart as PNG",
            data=buf.getvalue(),
            file_name=f"{symbol}_strategy_chart.png",
            mime="image/png"
        )