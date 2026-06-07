# ==========================================
# IMPORTS
# ==========================================

from flask import Flask, render_template, request
from pyngrok import ngrok
import yfinance as yf

# ==========================================
# FLASK APP
# ==========================================

app = Flask(__name__)

# ==========================================
# STOCK + CRYPTO MAP
# ==========================================

stock_map = {

    # NSE STOCKS

    "TCS": "TCS.NS",
    "TATA CONSULTANCY SERVICES": "TCS.NS",

    "RELIANCE": "RELIANCE.NS",
    "RELIANCE INDUSTRIES": "RELIANCE.NS",

    "INFY": "INFY.NS",
    "INFOSYS": "INFY.NS",

    "HDFCBANK": "HDFCBANK.NS",
    "HDFC BANK": "HDFCBANK.NS",

    "ICICIBANK": "ICICIBANK.NS",
    "ICICI BANK": "ICICIBANK.NS",

    "SBIN": "SBIN.NS",
    "STATE BANK OF INDIA": "SBIN.NS",

    "WIPRO": "WIPRO.NS",

    "TATASTEEL": "TATASTEEL.NS",
    "TATA STEEL": "TATASTEEL.NS",

    # CRYPTO

    "BTC": "BTC-USD",
    "BITCOIN": "BTC-USD",

    "ETH": "ETH-USD",
    "ETHEREUM": "ETH-USD",

    "DOGE": "DOGE-USD",
    "DOGECOIN": "DOGE-USD",

    "SOL": "SOL-USD",
    "SOLANA": "SOL-USD",

    "XRP": "XRP-USD",

    "BNB": "BNB-USD",

    # US STOCKS

    "APPLE": "AAPL",
    "AAPL": "AAPL",

    "TESLA": "TSLA",
    "TSLA": "TSLA",

    "AMAZON": "AMZN",
    "AMZN": "AMZN",

    "GOOGLE": "GOOGL",
    "GOOGL": "GOOGL",

    "MICROSOFT": "MSFT",
    "MSFT": "MSFT"
}

# ==========================================
# ANALYZE STOCK
# ==========================================

def analyze_stock(user_input):

    try:

        # ======================================
        # CLEAN INPUT
        # ======================================

        symbol = user_input.strip().upper()

        symbol = " ".join(symbol.split())

        # ======================================
        # FIND SYMBOL
        # ======================================

        found = False

        for key in stock_map:

            if symbol == key:

                symbol = stock_map[key]

                found = True

                break

        # AUTO NSE

        if not found:

            if ".NS" not in symbol and "-USD" not in symbol:

                symbol = symbol.replace(" ", "")

                symbol = symbol + ".NS"

        # ======================================
        # FETCH DATA
        # ======================================

        stock = yf.Ticker(symbol)

        hist = stock.history(
            period="6mo",
            interval="1d"
        )

        # ======================================
        # CHECK DATA
        # ======================================

        if hist.empty:

            return {
                "error": "Stock data not found"
            }

        # ======================================
        # COMPANY NAME
        # ======================================

        company_name = stock.info.get(
            "longName",
            symbol
        )

        # ======================================
        # CURRENT PRICE
        # ======================================

        current_price = round(
            float(hist["Close"].iloc[-1]),
            2
        )

        previous_price = round(
            float(hist["Close"].iloc[-2]),
            2
        )

        # ======================================
        # MOVING AVERAGES
        # ======================================

        ma20 = round(
            hist["Close"].rolling(20).mean().iloc[-1],
            2
        )

        ma50 = round(
            hist["Close"].rolling(50).mean().iloc[-1],
            2
        )

        # ======================================
        # RSI
        # ======================================

        delta = hist["Close"].diff()

        gain = delta.clip(lower=0)

        loss = -delta.clip(upper=0)

        avg_gain = gain.rolling(14).mean()

        avg_loss = loss.rolling(14).mean()

        rs = avg_gain / avg_loss

        rsi = round(
            100 - (100 / (1 + rs.iloc[-1])),
            2
        )

        # ======================================
        # HIGH / LOW
        # ======================================

        high = round(
            float(hist["High"].max()),
            2
        )

        low = round(
            float(hist["Low"].min()),
            2
        )

        volume = int(
            hist["Volume"].iloc[-1]
        )

        # ======================================
        # PRICE CHANGE
        # ======================================

        change = round(
            current_price - previous_price,
            2
        )

        change_percent = round(
            (change / previous_price) * 100,
            2
        )

        # ======================================
        # SIGNAL LOGIC
        # ======================================

        if current_price > ma20 and ma20 > ma50 and rsi > 55:

            trend = "Bullish 📈"

            signal = "BUY"

            probability = "High Breakout Chance"

            entry = round(current_price - 2, 2)

            exit_price = round(current_price + 10, 2)

            stoploss = round(current_price - 5, 2)

            target1 = round(current_price + 5, 2)

            target2 = round(current_price + 10, 2)

        elif current_price < ma20 and ma20 < ma50 and rsi < 45:

            trend = "Bearish 📉"

            signal = "SELL"

            probability = "High Breakdown Chance"

            entry = round(current_price - 2, 2)

            exit_price = round(current_price - 10, 2)

            stoploss = round(current_price + 5, 2)

            target1 = round(current_price - 5, 2)

            target2 = round(current_price - 10, 2)

        else:

            trend = "Sideways ➖"

            signal = "HOLD"

            probability = "Neutral Market"

            entry = "Wait"

            exit_price = "Wait"

            stoploss = "Neutral"

            target1 = "Breakout Needed"

            target2 = "Resistance Zone"

        # ======================================
        # RETURN DATA
        # ======================================

        return {

            "company": company_name,

            "symbol": symbol,

            "price": current_price,

            "change": change,

            "change_percent": change_percent,

            "trend": trend,

            "signal": signal,

            "probability": probability,

            "entry": entry,

            "exit_price": exit_price,

            "stoploss": stoploss,

            "target1": target1,

            "target2": target2,

            "high": high,

            "low": low,

            "volume": volume,

            "ma20": ma20,

            "ma50": ma50,

            "rsi": rsi
        }

    except Exception as e:

        return {
            "error": str(e)
        }

# ==========================================
# HOME PAGE
# ==========================================

@app.route("/", methods=["GET", "POST"])

def home():

    result = None

    if request.method == "POST":

        stock = request.form["stock"]

        result = analyze_stock(stock)

    return render_template(
        "index.html",
        result=result
    )

# ==========================================
# RUN APP
# ==========================================

if __name__ == "__main__":

    

    app.run(debug=True)