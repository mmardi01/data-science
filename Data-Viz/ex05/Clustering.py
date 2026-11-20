from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
from sqlalchemy import create_engine, text
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

def show_skewnes_hist(df):
    fig, axs = plt.subplots(3,1, figsize=(6, 7))
    df.hist(
        ax=axs,
        bins=40
    )
    fig.savefig(
        'hist.png',
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def show_elbow(clusters_nb, inertias):
    fig, ax = plt.subplots()
    ax.plot(clusters_nb, inertias)
    fig.savefig(
        'elbow.png',
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def segments_counts_bar(df):
    fig, ax = plt.subplots()
    colors = ['#3498DB', '#E67E22', '#2ECC71', '#9B59B6', '#F1C40F']
    df.plot(
        kind='barh',
        color=colors,
        ax=ax)
    plt.title('Customer Segments Distribution')
    plt.xlabel('Number of Customers')
    plt.ylabel('Customer Segment')
    fig.savefig(
            'segments.png',
            dpi=300,
            bbox_inches="tight"
        )
    
    plt.close(fig)

def main():
    DB_URL = "postgresql+psycopg2://mmardi:mysecretpassword@localhost:5432/piscineds"
    engine = create_engine(DB_URL)
    try:
        sql = text("""SELECT user_id,
                            COUNT(*) AS frequency,
                            SUM(price) AS monetary,
                            DATE '2023-03-01' - MAX(event_time)::date AS recency
                        FROM customers
                        WHERE event_type = 'purchase' and price > 0
                        GROUP BY user_id
                        HAVING SUM(price) >= 0;
                """)
        customer_df = pd.read_sql(sql, engine)  
        features = ["recency", 'frequency','monetary'] 
        X = customer_df[["recency", 'frequency','monetary']].copy()
        print('-'*32)
        print(' '*6,'DESCRIBE DATA')
        print('-'*32)
        print(X.describe())
        print('-'*32)
        print(' '*10,'SKEWNESS')
        print('-'*32)
        print(X.skew().to_string())
        show_skewnes_hist(X)

        # Reduce right skew in frequency and monetary
        X["frequency"] = np.log(X["frequency"])
        X["monetary"] = np.log(X["monetary"])
        print('-'*32)
        print(' '*6,'SKEWNESS AFTER LN()')
        print('-'*32)
        print(X.skew().to_string())
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        inertias = []
        labels = []
        K_values = range(1, 11)

        for k in K_values:
            model = KMeans(n_clusters=k, random_state=42)
            model.fit(X_scaled)
            inertias.append(model.inertia_)
            labels.append(model.labels_)
        show_elbow(K_values, inertias)
        customer_df["cluster"] = labels[4]
        # calculate av stats of each user after clustering
        cluster_profile = customer_df.groupby("cluster").agg(
            customers=("user_id", "count"),
            avg_recency=("recency", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean")
        ).round(2)
        cluster_profile["percentage"] = (
            cluster_profile["customers"] / len(customer_df) * 100
        ).round(2)
        print('-'*32)
        print(' '*6,'CLUSTERS PROFILE')
        print('-'*32)  
        print(cluster_profile)

        cluster_names = {
            0: "Inactive / Low-Value",
            1: "Loyal Customers",
            2: "VIP Customers",
            3: "Recent / Low-Engagement",
            4: "At-Risk Valuable"
        }

        customer_df['segment'] = customer_df["cluster"].map(cluster_names)
        print(customer_df["segment"].value_counts())
        segments_counts_bar(customer_df["segment"].value_counts())
    except Exception as e:
        print(f"Error running query: {e}")
        return

if __name__ == "__main__":
    main()
    