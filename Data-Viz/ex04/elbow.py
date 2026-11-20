from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.preprocessing import StandardScaler

def main():
    DB_URL = "postgresql+psycopg2://mmardi:mysecretpassword@localhost:5432/piscineds"
    engine = create_engine(DB_URL)
    try:
        sql = text("""SELECT user_id,
                        COUNT(*) AS frequency,
                        SUM(price) AS monetary
                    FROM customers
                    WHERE event_type = 'purchase'
                    GROUP BY user_id
            """)
        df = pd.read_sql(sql, engine)
        scaler = StandardScaler()
        x = df[["frequency", "monetary"]]
        res = scaler.fit_transform(x)
        inertias = []
        for k in range(1, 10):
            model = KMeans(n_clusters=k, n_init=10)
            model.fit(res)
            inertias.append(model.inertia_)
        plt.style.use('seaborn-v0_8-darkgrid')
        fig, ax = plt.subplots()
        ax.set_title('The Elbow Method')
        ax.set_xticks([2,4,6,8,14])
        ax.plot(range(1, 10), inertias,)
        print(inertias)
        fig.savefig(
                'elbow.png',
                dpi=300,
                bbox_inches="tight"
            )
    except Exception as e:
        print(f"Error running query: {e}")
        return

if __name__ == "__main__":
    main()