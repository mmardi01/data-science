import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text

def box_plot(df, filename, color="#7DBA7F", showfliers=False):
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, ax = plt.subplots()
    ax.boxplot(df, 
               showfliers=showfliers, 
            patch_artist=True,
            boxprops={
                'facecolor': color,
            },
            medianprops={
                'color': "#0F0F0F"
            },
           vert=False, widths=1.8)
    
    ax.set_yticks([])
    fig.savefig(
        filename,
        dpi=300,
        bbox_inches="tight"
    )
def main():
    DB_URL = "postgresql+psycopg2://mmardi:mysecretpassword@localhost:5432/piscineds"
    engine = create_engine(DB_URL)
    try:
        sql = text("""SELECT price, user_id, event_time, user_session
                                FROM customers
                                WHERE event_type = 'purchase'
                """)
        df = pd.read_sql(sql, engine)
        stats = df["price"].describe()
        stats = stats.map(lambda x: f"{x:.6f}")
        box_plot(df["price"], "plt1.png")
        box_plot(df["price"], "plt2.png", showfliers=True)
        print(stats.to_string())

        basket_per_user = df.groupby(['user_id', 'event_time']).agg(total_price=("price", "sum"))
        average = basket_per_user.groupby(['user_id']).agg(avg=("total_price", "mean"))
        
        box_plot(average['avg'], "plt3.png", color="#78AAC8")
    except Exception as e:
        print(f"Error running query: {e}")
        return


if __name__ == "__main__":
    main()