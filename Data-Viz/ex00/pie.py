import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text



def main():

    fig, axs = plt.subplot()
    DB_URL = "postgresql+psycopg2://mmardi:mysecretpassword@localhost:5432/piscineds"
    try:
        engine = create_engine(DB_URL)
        query = text("""SELECT event_type, 
                            COUNT(*) AS event_count 
                            FROM customers
                            GROUP BY event_type 
                            ORDER BY event_count DESC;""")
        with engine.connect() as conn:
            df = pd.read_sql_query(query, conn)
        fig, ax = plt.subplots(figsize=(8, 8), dpi=100)
        ax.pie(
            df['event_count'], 
            labels=df['event_type'],
            autopct='%1.1f%%', 
            wedgeprops={'edgecolor': 'white', 'linewidth': 1}
        )
        fig.savefig('result.png')
    except Exception as e:
        print(f"Failed to read data: {e}")
if __name__ == "__main__":
    main()
