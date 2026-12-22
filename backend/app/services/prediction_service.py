import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor

COLUMNS = ["Open", "High", "Low", "Close", "Volume"]
FEATURES = [
    "Return_1", "Return_5", "Return_10",
    "Close_vs_SMA5", "Close_vs_SMA20", "Close_vs_EMA20",
    "Volatility_10", "Range", "Volume_ratio",
]


def _build_features(df: pd.DataFrame) -> pd.DataFrame:
    close = df["Close"]
    out = pd.DataFrame(index=df.index)
    out["Return_1"] = close.pct_change(1)
    out["Return_5"] = close.pct_change(5)
    out["Return_10"] = close.pct_change(10)
    out["Close_vs_SMA5"] = close / close.rolling(5).mean() - 1
    out["Close_vs_SMA20"] = close / close.rolling(20).mean() - 1
    out["Close_vs_EMA20"] = close / close.ewm(span=20, adjust=False).mean() - 1
    out["Volatility_10"] = close.pct_change().rolling(10).std()
    out["Range"] = (df["High"] - df["Low"]) / close
    out["Volume_ratio"] = df["Volume"] / df["Volume"].rolling(20).mean()
    return out.replace([np.inf, -np.inf], np.nan)


def predict_stock_price(symbol: str) -> dict:
    """Estimate the next trading day's close with a small XGBoost model.

    The model learns the next-day *return* (not the raw price), which avoids the
    common mistake of a tree model being unable to predict prices above its training range.
    """
    try:
        df = yf.download(symbol, period="3y", progress=False, auto_adjust=False)
        if df.empty:
            return {"error": f"No historical stock data found for {symbol}."}

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        missing = [c for c in COLUMNS if c not in df.columns]
        if missing:
            return {"error": f"Missing stock columns: {missing}"}

        df = df[COLUMNS].apply(pd.to_numeric, errors="coerce").dropna()
        current_price = float(df["Close"].iloc[-1])

        features = _build_features(df)
        target = df["Close"].shift(-1) / df["Close"] - 1  # next-day return

        usable = features.join(target.rename("Target")).dropna()
        if len(usable) < 120:
            return {
                "current_price": round(current_price, 2),
                "predicted_price": round(current_price, 2),
                "expected_change_percent": 0.0,
                "recommendation": "HOLD",
                "model_mae": None,
            }

        split = int(len(usable) * 0.8)
        train, test = usable.iloc[:split], usable.iloc[split:]

        model = XGBRegressor(
            n_estimators=200, learning_rate=0.03, max_depth=3,
            subsample=0.8, colsample_bytree=0.8, random_state=42,
        )
        model.fit(train[FEATURES].astype(float), train["Target"])

        # Error on data the model has not seen, converted to price units
        test_pred = model.predict(test[FEATURES].astype(float))
        mae_price = float(mean_absolute_error(test["Target"], test_pred)) * current_price

        # Retrain on everything, then predict from the LATEST row (today's close)
        model.fit(usable[FEATURES].astype(float), usable["Target"])
        latest = features.iloc[[-1]][FEATURES].astype(float)
        if latest.isna().any(axis=None):
            return {"error": "Not enough recent data to make a prediction."}

        predicted_return = float(model.predict(latest)[0])
        predicted_price = current_price * (1 + predicted_return)
        change = predicted_return * 100

        # A one-day estimate is small, so use tighter thresholds than a weekly move
        recommendation = "BUY" if change > 0.5 else "SELL" if change < -0.5 else "HOLD"

        return {
            "current_price": round(current_price, 2),
            "predicted_price": round(predicted_price, 2),
            "expected_change_percent": round(change, 2),
            "recommendation": recommendation,
            "model_mae": round(mae_price, 2),
        }
    except Exception as e:
        print(f"Prediction error for {symbol}:", e)
        return {"error": "Unable to calculate a prediction for this stock."}
