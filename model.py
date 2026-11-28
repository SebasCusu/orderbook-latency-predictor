from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np

class Model:
    def __init__(self, test_size:float, random_state:int=42, dataset:str='LOB_SBER.csv'):
        self.test_size = test_size
        self.random_state = random_state
        self.dataset = dataset
        
        # Cap rows for speed; the CSV uses semicolons and has a header.
        self.df = pd.read_csv(dataset, sep=";", nrows=300_000)
        
        # This dataset formats timestamps as "dd:mm:yyyy HH:MM:SS.mmm".
        dt = pd.to_datetime(self.df["timestamp"], format="%d:%m:%Y %H:%M:%S.%f")
        # Target = milliseconds until the next snapshot (what we predict).
        self.df["target_ms"] = (dt.shift(-1) - dt).dt.total_seconds() * 1000.0
        # Drop the final row (no next timestamp) and gaps above 5 seconds.
        self.df = self.df[(self.df["target_ms"] >= 0) & (self.df["target_ms"] <= 5000)].dropna()

        # Top 3 book levels; level 1 is the best bid/ask.
        self.feature_cols = [
            "bid_volume_1", "bid_price_1",
            "ask_volume_1", "ask_price_1",
            "bid_volume_2", "ask_volume_2",
            "bid_volume_3", "ask_volume_3",
        ]
    
        self.X = self.df[self.feature_cols]
        self.y = self.df["target_ms"]
        
        self.scaler = StandardScaler()
        self.model = LinearRegression()
        
    def train_and_evaluate(self)-> dict:
        # No shuffle: train on the past, test on the future (no look-ahead).
        X_train, X_test, y_train, y_test = train_test_split(
            self.X, self.y, test_size=self.test_size, shuffle=False
        )

        # Fit the scaler on training data only to avoid leakage.
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        self.model.fit(X_train_scaled, y_train)
        preds = self.model.predict(X_test_scaled)

        # return the MAE and MSE of our model
        mae = mean_absolute_error(y_test, preds)
        mse = mean_squared_error(y_test, preds)
        
        return {
            "mae":mae,
            "mse":mse
        }

    def predict(self, df:pd.DataFrame)-> np.ndarray:
        # Input must have the same feature columns; output is predicted ms.
        scaled_data = self.scaler.transform(df[self.feature_cols])
        predicted_mls = self.model.predict(scaled_data)
        return predicted_mls
