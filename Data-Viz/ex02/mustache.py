import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text

def box_plot(plt_stats, min, max):
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, ax = plt.subplots()

    ax.bxp(plt_stats, showfliers=False, 
            patch_artist=True,
            boxprops={
                'facecolor': "#7DBA7F",
            },
            medianprops={
                'color': "#0F0F0F"
            },
           vert=False, widths=2)
    ax.set_yticks([])

    fig.savefig(
        'box_plt.png',
        dpi=300,
        bbox_inches="tight"
    )
def main():
    DB_URL = "postgresql+psycopg2://mmardi:mysecretpassword@localhost:5432/piscineds"
    engine = create_engine(DB_URL)
    try:
        sql = text("""WITH quartiles AS (SELECT COUNT(price) AS count,
                                    AVG(price) AS mean,
                                    STDDEV(price) AS std,
                                    MIN(price) AS min,
                                    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY price) AS "25%",
                                    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY price) AS "50%",
                                    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY price) AS "75%",
                                    MAX(price) AS max
                                FROM customers
                                WHERE event_type = 'purchase'
                            ),
                            fences AS (
                                SELECT
                                    *,
                                    "75%" - "25%" AS iqr,
                                    "25%" - 1.5 * ("75%" - "25%") AS lower_fence,
                                    "75%" + 1.5 * ("75%" - "25%") AS upper_fence
                                FROM quartiles
                            )
                            SELECT
                                f.*,
                                p.whislo,
                                p.whishi,
                                p.outliers
                            FROM fences f
                            CROSS JOIN LATERAL (
                                SELECT
                                    MIN(c.price) FILTER (
                                        WHERE c.price >= f.lower_fence
                                        AND c.price <= f.upper_fence
                                    ) AS whislo,

                                    MAX(c.price) FILTER (
                                        WHERE c.price >= f.lower_fence
                                        AND c.price <= f.upper_fence
                                    ) AS whishi,

                                    ARRAY_AGG(c.price) FILTER (
                                        WHERE c.price < f.lower_fence
                                        OR c.price > f.upper_fence
                                    ) AS outliers

                                FROM customers c
                                WHERE c.event_type = 'purchase'
                            ) p;
                """)
        df = pd.read_sql(sql, engine)
        
        outliers = df.iloc[0]['outliers']
        whishi= df.iloc[0]['whishi']
        whislo= df.iloc[0]['whislo']

        df.drop(columns=['outliers', 'lower_fence', 'upper_fence', 'iqr', 'whishi', 'whislo'], inplace=True)
        stats = df.iloc[0]
        plot_stats = [{
                        "label": "",
                        "whislo": whislo,
                        "q1": stats['25%'],
                        "med": stats['50%'],
                        "q3": stats['75%'],
                        "whishi": whishi,
                        "fliers": outliers
                    }]
        stats = stats.map(lambda x: f"{x:.6f}")
        print(stats.to_string())
        box_plot(plot_stats, whislo, whishi)
    except Exception as e:
        print(f"Error running query: {e}")
        return

main()