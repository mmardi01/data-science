import pandas as pd

def main():
    train_df = pd.read_csv('../Train_knight.csv')
    train_df['knight'] = train_df['knight'].map({
        'Jedi': 1,
        'Sith': 0
        })
    corr = train_df.corr()['knight']
    corr = corr.sort_values().abs().sort_values(ascending=False)
    print(corr.to_string())

if __name__ == "__main__":
    main()