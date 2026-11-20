from psycopg2 import connect

def get_connection():
    return connect(database="piscineds", 
                            user='mmardi', 
                            password='mysecretpassword', 
                            host="localhost", port=5432)

def main():
    SQL = """--sql
        alter table customers  add column category_id BIGINT, add column category_code TEXT, add column brand TEXT;
        with cleaned_items as (
            SELECT
                product_id,
                MAX(category_id) AS category_id,
                MAX(category_code) AS category_code,
                MAX(brand) AS brand
            FROM items
            WHERE category_id IS NOT NULL
            GROUP BY product_id)
            update customers 
            set category_id = ci.category_id, category_code =   ci.category_code, brand  = ci.brand
                from cleaned_items ci 
                where customers.product_id = ci.product_id;
        """
    connection = None
    try:
        print("Connecting to db")
        connection = get_connection()
        curr = connection.cursor()
        print("start joining customers with items")
        curr.execute(SQL)
        connection.commit()
        print("done joining customers with items")
    except Exception as e:
        print("Failed to join customers with items")
        if connection:
            connection.rollback()
    finally:
        if connection:
            curr.close()
            connection.commit()
if __name__ == "__main__":
    main()