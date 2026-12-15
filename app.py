
import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="BTC AI Trader", page_icon="₿", layout="wide")

CAPITAL = 200.0
FEE = 0.001

st.title("₿ BTC AI TRADER")
st.caption("Robot Bitcoin – Simulation automatique")

@st.cache_data(ttl=300)
def get_data():
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": "BTCUSDT", "interval": "1h", "limit": 500}
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()
    df = pd.DataFrame(data, columns=[
        "time", "open", "high", "low", "close",
        "volume", "close_time", "quote_volume",
        "trades", "buy_volume", "buy_quote", "ignore"
    ])
    df["close"] = df["close"].astype(float)
    df["time"] = pd.to_datetime(df["time"], unit="ms")
    return df[["time", "close"]]

try:
    df = get_data()
    df["SMA20"] = df["close"].rolling(20).mean()
    df["SMA50"] = df["close"].rolling(50).mean()

    df["signal"] = 0
    df.loc[df["SMA20"] > df["SMA50"], "signal"] = 1

    cash = CAPITAL
    btc = 0.0
    values = []
    trades = []

    for i in range(50, len(df)):
        price = df["close"].iloc[i]
        signal = df["signal"].iloc[i]

        if signal == 1 and btc == 0:
            btc = (cash * (1 - FEE)) / price
            cash = 0
            trades.append("ACHAT")
        elif signal == 0 and btc > 0:
            cash = btc * price * (1 - FEE)
            btc = 0
            trades.append("VENTE")

        values.append(cash + btc * price)

    final_price = df["close"].iloc[-1]
    portfolio = cash + btc * final_price
    profit = portfolio - CAPITAL

    st.subheader("Marché Bitcoin")

    c1, c2, c3 = st.columns(3)
    c1.metric("Prix BTC", f"{final_price:,.2f} $")
    c2.metric("Capital simulé", f"{portfolio:.2f} €")
    c3.metric("Résultat", f"{profit:+.2f} €")

    st.subheader("Analyse technique")
    last = df.iloc[-1]

    if last["SMA20"] > last["SMA50"]:
        st.success("SIGNAL : ACHAT / POSITION LONGUE")
    else:
        st.warning("SIGNAL : VENTE / RESTER EN EUROS")

    st.line_chart(df.set_index("time")[["close", "SMA20", "SMA50"]])

    st.subheader("Historique de la simulation")
    st.write(f"Nombre de transactions : {len(trades)}")
    st.write(f"Capital initial : {CAPITAL:.2f} €")
    st.write(f"Frais simulés : 0,10 % par transaction")
    st.write(f"Position actuelle : {'Bitcoin' if btc > 0 else 'Euros'}")

    st.caption("Simulation historique indicative. Aucun ordre réel n'est envoyé.")

except Exception as e:
    st.error("Impossible de récupérer les données Bitcoin.")
    st.write(str(e))
    st.info("Réessaie dans quelques minutes.")
