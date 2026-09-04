
import yfinance as yf
import pandas as pd

from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error

def predict_stock_price(symbol):

    try:

        print(
            f"Getting historical data for {symbol}"
        )


        df = yf.download(
            symbol,
            period="2y",
            progress=False,
            auto_adjust=False
        )

        if df.empty:

            return {
                "error":
                    f"No historical stock data found for {symbol}."
            }


        if isinstance(
            df.columns,
            pd.MultiIndex
        ):

            df.columns = (
                df.columns
                .get_level_values(0)
            )

        required_columns = [
            "Open",
            "High",
            "Low",
            "Close",
            "Volume"
        ]

        missing_columns = [
            col
            for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:

            return {
                "error":
                    f"Missing stock columns: "
                    f"{missing_columns}"
            }

        df = df[
            required_columns
        ].copy()


        for column in required_columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )


        df["SMA_5"] = (
            df["Close"]
            .rolling(5)
            .mean()
        )

        df["SMA_20"] = (
            df["Close"]
            .rolling(20)
            .mean()
        )

        df["EMA_20"] = (
            df["Close"]
            .ewm(
                span=20,
                adjust=False
            )
            .mean()
        )

        df["Daily_Return"] = (
            df["Close"]
            .pct_change()
        )

        df["Volatility"] = (
            df["Daily_Return"]
            .rolling(10)
            .std()
        )


        df["Target"] = (
            df["Close"]
            .shift(-1)
        )


        df.dropna(
            inplace=True
        )


        if len(df) < 60:

            current_price = float(
                df["Close"].iloc[-1]
            )

            return {

                "current_price":
                    round(
                        current_price,
                        2
                    ),

                "predicted_price":
                    round(
                        current_price,
                        2
                    ),

                "expected_change_percent":
                    0.0,

                "recommendation":
                    "HOLD",

                "model_mae":
                    None

            }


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


        split = int(
            len(df) * 0.8
        )

        X_train = X.iloc[
            :split
        ]

        X_test = X.iloc[
            split:
        ]

        y_train = y.iloc[
            :split
        ]

        y_test = y.iloc[
            split:
        ]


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


        predictions = model.predict(
            X_test
        )


        mae = float(
            mean_absolute_error(
                y_test,
                predictions
            )
        )

        latest = X.tail(1)

        predicted_price = float(
            model.predict(
                latest
            )[0]
        )

        current_price = float(
            df["Close"].iloc[-1]
        )

        change = (
            (
                predicted_price
                - current_price
            )
            / current_price
        ) * 100

        change = float(change)

        if change > 2:

            recommendation = "BUY"

        elif change < -2:

            recommendation = "SELL"

        else:

            recommendation = "HOLD"

        return {

            "current_price":
                round(
                    current_price,
                    2
                ),

            "predicted_price":
                round(
                    predicted_price,
                    2
                ),

            "expected_change_percent":
                round(
                    change,
                    2
                ),

            "recommendation":
                recommendation,

            "model_mae":
                round(
                    mae,
                    2
                )

        }

    except Exception as e:

        print(
            f"Prediction error for {symbol}:",
            e
        )

        return {
            "error":
                str(e)
        }