from psycopg2 import connect
from psycopg2.errors import DuplicateObject

def get_connection():
    return connect(database="piscineds", 
                            user='mmardi', 
                            password='mysecretpassword', 
                            host="localhost", port=5432)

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
        cursor.fetchone()[0]
        cursor.close()
    except Exception as err:
        connection.rollback()
        raise err

def load_csv(connection, path, table_name):  
    try:
        cursor = connection.cursor()
        if check_table_exist(connection,table_name):
            print(f"Table {table_name} already exists")
            cursor.close()
            return
        
        CREATE_TABLE_SQL = f"""--sql
            CREATE TABLE {table_name} (
                product_id      INTEGER,
                category_id     BIGINT,
                category_code   TEXT,
                brand           TEXT
            )
        """
        with open(path, 'r') as file:
            print(f"Creating table {table_name}.")
            next(file)
            cursor.execute(CREATE_TABLE_SQL)
            cursor.copy_from(file, table_name, sep=',', null='')
        connection.commit()
        print(f"{table_name} created successfully.")

    except Exception as e:
        print("Rolling back")
        connection.rollback()
        raise e
    finally:
        cursor.close()

def main():
    file_path = '/home/mmardi/subject/items/item.csv'
    connection = None
    try:
        connection = get_connection()
        load_csv(connection, file_path ,'items')
    except Exception as e:
        if connection:
            connection.rollback()
        print("Failed to create table.")
    finally:
        if connection:
            connection.close()
        print("Database connection closed.")

if __name__ == "__main__":
    main()