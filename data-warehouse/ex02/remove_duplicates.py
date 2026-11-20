from psycopg2 import connect

def get_connection():
    return connect(database="piscineds", 
                            user='mmardi', 
                            password='mysecretpassword', 
                            host="localhost", port=5432)

def main():
    SQL = """--sql
        with dup_customers as (
            select  c1.CTID 
            from customers c1
            join customers c2
                on c1.event_type = c2.event_type
            and c1.product_id = c2.product_id
            and c1.user_id = c2.user_id
            and c1.user_session = c2.user_session
            and EXTRACT(EPOCH FROM (c1.event_time - c2.event_time)) <= 1
            and EXTRACT(EPOCH FROM (c1.event_time - c2.event_time)) > 0
        )
        DELETE FROM customers 
        where ctid IN (select ctid from dup_customers);
    """
    connection = None
    try:
        print("Connecting to db")
        connection = get_connection()
        curr = connection.cursor()
        print("Deleting customers duplicated row")
        curr.execute(SQL)
        connection.commit()
        print("customers duplicated row deleted successfully")
    except Exception as e:
        print("Failed to delete dulicated rows from customers table")
        if connection:
            connection.rollback()
    finally:
        if connection:
            curr.close()
            connection.commit()

if __name__ == "__main__":
    main()