from model import Model
from database import Database
from model import sample_df

def main():
    
    db = Database()
    mod = Model(0.2)
    
    eval_data = mod.train_and_evaluate()
    mae = eval_data["mae"]
    mse = eval_data["mse"]
    
    print(f"MAE: {mae:.2f}")
    print(f"MSE: {mse:.2f}")

    mls = mod.predict(sample_df)
    print(f"\nPredicted Miliseconds: {mls}")
    
    db.insert_data(sample_df,mls[0])
    print(f"\nDatabase Results:")
    print(db.view_data())
    
if __name__ == '__main__':
    main()