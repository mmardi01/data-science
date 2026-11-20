import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text

def number_of_customers_chart(ax, df):
        ax.grid(visible=True, color='w')
        ax.margins(x=0)
        month_starts = df.drop_duplicates(subset=['event_month'], keep='first')
        ax.plot(df['event_day'], df["count"], color="#2b5c8f", linewidth=1.0)
        ax.set_xticks(month_starts['event_day'])
        ax.set_xticklabels(month_starts['event_month'])
        ax.set_ylabel('Number of customers', fontsize=8)

def total_sales_chart(ax, df):
    ax.margins(x=0.03)
    ax.grid(visible=False,  axis='x')
    
    ax.bar(df['event_month'], df['sum']  / 1e6, color="#B6C5D8", edgecolor="white",)
    ax.set_ylabel('total sales in million of ₳', fontsize=10)
    ax.set_xlabel('month', fontsize=10)


def execute_query(engine, query):

    with engine.connect() as conn:
        return pd.read_sql(
            query,
            conn,
        )

def save_chart(filename, chart_function, df):
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, ax = plt.subplots()
    ax.tick_params(axis='both', length=0)
    ax.set_facecolor(color="#EAEAF2")
    ax.set_xlabel('')
    chart_function(ax, df)
    for spin in ax.spines.values():
        spin.set_visible(False)

    fig.savefig(
        filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

def load_number_of_customers(engine):
    query = text("""select count(distinct user_id),
                            DATE_TRUNC('day', event_time) as event_day,
                            TO_CHAR(event_time, 'Mon') as event_month
                        from customers
                        where event_type = 'purchase'
                        group by event_day, event_month;""")
    return execute_query(engine, query)

def load_total_sales(engine):
    query = text("""select sum(price),
                        TO_CHAR(event_time, 'Mon') as event_month,
                        DATE_TRUNC('Month', event_time) as date
                    from customers
                    where event_type = 'purchase'
                    group by  event_month, date
                    order by date;
            """)
    return execute_query(engine, query)

def load_avg_spent_customer_chart(ax, df):
    ax.margins(0)
    month_starts = df.drop_duplicates(subset=['event_month'], keep='first')
    ax.set_xticks(month_starts['event_day'])
    ax.set_yticks(list(range(0, 61, 5)))
    ax.set_xticklabels(month_starts['event_month'])
    ax.set_ylim(top=60) 
    ax.fill_between(df['event_day'], df['avg_spend_per_customer'] , color="#B6C5D8")
    ax.set_ylabel('average spend/customers in ₳', fontsize=10)


def load_avg_spent_customer(engine):
    query = text("""SELECT SUM(price) / COUNT(DISTINCT user_id) AS avg_spend_per_customer,
                        DATE(event_time) AS event_day,
                        TO_CHAR(event_time, 'Mon') as event_month
                    FROM customers
                    WHERE event_type = 'purchase'
                    GROUP BY event_day, event_month
                    ORDER BY event_day;
    """)
    return execute_query(engine, query)

def main():
    DB_URL = "postgresql+psycopg2://mmardi:mysecretpassword@localhost:5432/piscineds"
    try:
        engine = create_engine(DB_URL)
        number_of_cusotmers = load_number_of_customers(engine)
        total_sales = load_total_sales(engine)
        avg_spent_customer = load_avg_spent_customer(engine)
        print(avg_spent_customer)
        save_chart('number_of_customers.png', chart_function=number_of_customers_chart, df=number_of_cusotmers)
        save_chart('total_sales.png', chart_function=total_sales_chart, df=total_sales)
        save_chart('avg_spent_customers.png', chart_function=load_avg_spent_customer_chart, df=avg_spent_customer)
    
    except Exception as e:
        print(f"Failed to display data: {e}")

if __name__ == "__main__":
    main()