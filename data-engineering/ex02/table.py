from psycopg2 import connect

def load_csv(path, table_name):

    connection = connect(database="piscineds", 
                        user='mmardi', 
                        password='mysecretpassword', 
                        host="localhost", port=5432)
    cursor = connection.cursor()
    try:
        CREATE_TABLE_SQL = f""" 
                CREATE TYPE event_type AS ENUM ('cart', 'purchase', 'remove_from_cart', 'view');
                CREATE TABLE {table_name} (
                event_time      TIMESTAMP,
                event_type      event_type,
                product_id      INTEGER,
                PRICE           REAL,
                user_id         BIGINT,
                user_session    TEXT
                )
            """
        with open(path, 'r') as file:
            next(file)
            cursor.execute(CREATE_TABLE_SQL)
            cursor.copy_from(file, table_name, sep=',')
        connection.commit()

    except Exception as e:
        connection.rollback()
        print(e)
        print("Failed to connect to db")
    finally:
        cursor.close()
        connection.close()
        print("Database connection closed.")

if __name__ == "__main__":
    load_csv("/home/mmardi/subject/customer/data_2022_oc.csv", "data_2022_oct")