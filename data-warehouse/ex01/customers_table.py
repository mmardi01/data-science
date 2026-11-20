from psycopg2 import connect

def get_connection():
    return connect(database="piscineds", 
                            user='mmardi', 
                            password='mysecretpassword', 
                            host="localhost", port=5432)

def main():
    SQL = """--sql
        CREATE TABLE IF NOT EXISTS  customers AS
            SELECT * FROM data_2022_oct
                UNION
            SELECT * FROM  data_2022_nov
                UNION
            SELECT * FROM  data_2022_dec
                UNION
            SELECT * FROM  data_2023_jan
                UNION
            SELECT * FROM  data_2023_feb;
    """
    connection = None
    
    try:
        print("Connecting to db")
        connection = get_connection()
        curr = connection.cursor()
        print("Creating customers table")
        curr.execute(SQL)
        connection.commit()
        print("Customers tabel created successfully")
    except Exception as e:
        print(f"Failed to create customers table. [LOG] error: {e}")
        if connection:
            connection.rollback()
    finally:
        if connection:
            curr.close()
            connection.commit()

if __name__ == "__main__":
    main()