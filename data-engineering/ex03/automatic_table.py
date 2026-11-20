from psycopg2 import connect
from os import listdir, path
from psycopg2.errors import DuplicateObject

def get_connection():
    return connect(database="piscineds", 
                            user='mmrdi', 
                            password='mysecretpassword', 
                            host="localhost", port=5432)


def create_event_type(connection):
    try:
        cursor = connection.cursor()
        cursor.execute("CREATE TYPE event_type AS ENUM ('cart', 'purchase', 'remove_from_cart', 'view');")
        cursor.close()
        connection.commit()
        print("Type event_type created successfully.")
    except DuplicateObject:
        cursor.close()
        connection.commit()
        print("Type already exists. Skipping creation.")
    except Exception as err:
        connection.rollback()
        raise err

def check_table_exist(connection, table_name):
    try:

        cursor = connection.cursor()
        cursor.execute(f"""
            SELECT EXISTS (
                SELECT 1 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = '{table_name}'
            );""")
        val = cursor.fetchone()[0]
        cursor.close()
        return val
    except Exception as err:
        connection.rollback()
        raise err

def load_csv(connection, path, table_name):  
    try:
        cursor = connection.cursor()
        if check_table_exist(connection,table_name):
            print(f"Table {table_name} already exists")
            return
        
        CREATE_TABLE_SQL = f""" 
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
            print(f"Creating table {table_name}.")
            next(file)
            cursor.execute(CREATE_TABLE_SQL)
            cursor.copy_from(file, table_name, sep=',')
        connection.commit()
        print(f"{table_name} created successfully.")

    except Exception as e:
        connection.rollback()
        raise e
    finally:
        cursor.close()

def main():
    FOLDER_PATH = '/home/mmardi/subject/customer/'
    files = listdir(FOLDER_PATH)
    connection = None
    try:
        connection = get_connection()
        create_event_type(connection)
        for file in files:
            print(file)
            if path.splitext(file)[1] != '.csv':
                continue
            file_path = f"{FOLDER_PATH}{file}"
            load_csv(connection, file_path ,path.splitext(file)[0])
    except Exception as e:
        if connection:
            connection.rollback()
        print(e)
    finally:
        if connection:
            connection.close()
        print("Database connection closed.")

if __name__ == "__main__":
    main()