import random
from datetime import datetime, timedelta
from database import connect_database, insert_save_listings

def generate_and_insert(n, batch_size=1000):
    base_date = datetime.now()

    with connect_database() as conn:
        cursor = conn.cursor()

        for start in range(0, n, batch_size):
            end = min(start + batch_size, n)

            for i in range(start, end):
                datestamp = (base_date - timedelta(days=i)).strftime("%Y-%m-%d")
                journal = f"Auto test #{i} random {random.randint(1, 1000)}"
                insert_save_listings(cursor, datestamp, journal)

            conn.commit()
            print(f"Inserted {end}/{n} rows")

if __name__ == "__main__":
    generate_and_insert(100000)
    print("Bulk test data inserted!")
