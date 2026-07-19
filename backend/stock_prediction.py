import yfinance as yf
import pandas as pd

from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error


def predict_stock_price(symbol):

    try:

        # -----------------------------
        # Download Historical Data
        # -----------------------------
        df = yf.download(
            symbol,
            period="2y",
            progress=False
        )

        if df.empty:
            return {
                "error": "No stock data found."
            }

        # Handle MultiIndex Columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Required Columns
        df = df[
            [
                "Open",
                "High",
                "Low",
                "Close",
                "Volume"
            ]
        ].copy()

        # Convert all columns to float
        for col in df.columns:
            df[col] = df[col].astype(float)

        # -----------------------------
        # Feature Engineering
        # -----------------------------

        df["SMA_5"] = df["Close"].rolling(5).mean()

        df["SMA_20"] = df["Close"].rolling(20).mean()

        df["EMA_20"] = df["Close"].ewm(
            span=20,
            adjust=False
        ).mean()

        df["Daily_Return"] = df["Close"].pct_change()

        df["Volatility"] = (
            df["Daily_Return"]
            .rolling(10)
            .std()
        )

        # Target = Tomorrow Closing Price
        df["Target"] = df["Close"].shift(-1)

        df.dropna(inplace=True)

        # -----------------------------
        # Features
        # -----------------------------

        features = [

            "Open",

            "High",

            "Low",

            "Close",

            "Volume",

            "SMA_5",

            "SMA_20",

            "EMA_20",

            "Daily_Return",

            "Volatility"

        ]

        X = df[features]

        y = df["Target"]

        # -----------------------------
        # Train / Test Split
        # -----------------------------

        split = int(len(df) * 0.80)

        X_train = X.iloc[:split]

        X_test = X.iloc[split:]

        y_train = y.iloc[:split]

        y_test = y.iloc[split:]

        # -----------------------------
        # Train Model
        # -----------------------------

        model = XGBRegressor(

            n_estimators=300,

            learning_rate=0.05,

            max_depth=6,

            subsample=0.8,

            colsample_bytree=0.8,

            objective="reg:squarederror",

            random_state=42

        )

        model.fit(
            X_train,
            y_train
        )

        # -----------------------------
        # Model Evaluation
        # -----------------------------

        predictions = model.predict(X_test)

        mae = float(
            mean_absolute_error(
                y_test,
                predictions
            )
        )

        # -----------------------------
        # Predict Next Day
        # -----------------------------

        latest = X.tail(1)

        predicted_price = float(
            model.predict(latest)[0]
        )

        current_price = float(
            df["Close"].iloc[-1]
        )

        change = float(
            (
                predicted_price - current_price
            )
            / current_price
            * 100
        )

        # -----------------------------
        # Recommendation
        # -----------------------------

        if change > 2:
            recommendation = "BUY"

        elif change < -2:
            recommendation = "SELL"

        else:
            recommendation = "HOLD"

        # -----------------------------
        # Response
        # -----------------------------

        return {

            "symbol": str(symbol.upper()),

            "current_price": float(
                round(current_price, 2)
            ),

            "predicted_price": float(
                round(predicted_price, 2)
            ),

            "expected_change_percent": float(
                round(change, 2)
            ),

            "recommendation": str(
                recommendation
            ),

            "model_mae": float(
                round(mae, 2)
            )

        }

    except Exception as e:

        return {

            "error": str(e)

        }