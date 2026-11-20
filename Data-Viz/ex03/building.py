import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text




def main():
    DB_URL = "postgresql+psycopg2://mmardi:mysecretpassword@localhost:5432/piscineds"
    engine = create_engine(DB_URL)
    try:
        sql = text("""SELECT user_id,
                        COUNT(*) AS frequency,
                        SUM(price) AS monetary
                    FROM customers
                    WHERE event_type = 'purchase'
                    GROUP BY user_id;
            """)

        
        df = pd.read_sql(sql, engine)
        plt.style.use('seaborn-v0_8-darkgrid')
        fig, (ax1, ax2) = plt.subplots(nrows=1, ncols=2, figsize=(25, 10))
        ax1.hist(df['frequency'], color="#B6C5D8", edgecolor='w', bins=list(range(1, 42, 8)))
        ax2.hist(df['monetary'], color="#B6C5D8", edgecolor='w', bins=list(range(-30, 220, 50)))
        ax1.set_xticks(list(range(0,40, 10)))
        ax2.set_xticks(list(range(0,248, 50)))
        ax1.set_xlabel('frequency', fontsize=15)
        ax2.set_xlabel('monetary value in ₳', fontsize=15)
        ax1.set_ylabel('customers', fontsize=15)
        ax2.set_ylabel('customers', fontsize=15)
        
        fig.savefig(
                'box_plt.png',
                dpi=300,
                bbox_inches="tight"
            )
    except Exception as e:
        print(f"Error running query: {e}")
        return

if __name__ == "__main__":
    main()