import sqlite3
import pandas as pd

class Database: #Iniatilizing atributes
    def __init__(self, db_name:str ='my_db.db'):
        self.db_name = db_name
        self.create_table()
        
    def create_table(self)-> None:
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                # IF NOT EXISTS makes re-initialization harmless.
                # milliseconds is the latency label for each snapshot.
                cursor.execute('''CREATE TABLE IF NOT EXISTS orderbook_data (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            bid_volume_1 INTEGER,
                            bid_price_1 REAL,
                            ask_volume_1 INTEGER,
                            ask_price_1 REAL,
                            bid_volume_2 INTEGER,
                            ask_volume_2 INTEGER,
                            bid_volume_3 INTEGER,
                            ask_volume_3 INTEGER,
                            milliseconds REAL)''')
                
        except sqlite3.Error as e:
            print(f"{e}")
            
    def insert_data(self, df: pd.DataFrame, milliseconds: float) -> None:
        try:
            row = df.iloc[0]  # Only the first snapshot row is stored.
            # Native types: sqlite3 cannot bind numpy.int64 values.
            values = (
                int(row["bid_volume_1"]), float(row["bid_price_1"]),
                int(row["ask_volume_1"]), float(row["ask_price_1"]),
                int(row["bid_volume_2"]), int(row["ask_volume_2"]),
                int(row["bid_volume_3"]), int(row["ask_volume_3"]),
                float(milliseconds),
            )
            with sqlite3.connect(self.db_name) as conn:
                conn.execute(
                    """
                    INSERT INTO orderbook_data (
                        bid_volume_1, bid_price_1, ask_volume_1, ask_price_1,
                        bid_volume_2, ask_volume_2, bid_volume_3, ask_volume_3,
                        milliseconds
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    values,
                )
    
        except sqlite3.Error as e:
            print(f"{e}")
            
    def view_data(self)-> pd.DataFrame|None:
        try:
            with sqlite3.connect(self.db_name) as conn:
                return pd.read_sql_query("SELECT * FROM orderbook_data", conn)
            
        except sqlite3.Error as e:
            print(f"{e}")
            return None
