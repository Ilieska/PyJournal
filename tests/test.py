import random
import string
from io import StringIO
from datetime import datetime, timedelta
from src.pyjournal.db import connect_database

def generate_and_insert_copy(n, text_size=10000, batch_size=5000):
    base_date = datetime.now()

    with connect_database() as conn:
        cursor = conn.cursor()

        for start in range(0, n, batch_size):
            end = min(start + batch_size, n)
            buffer = StringIO()

            for i in range(start, end):
                datestamp = (base_date - timedelta(days=i)).strftime("%Y-%m-%d")

                # Random text is less compressible than "x" * text_size
                random_text = "".join(random.choices(string.ascii_letters + string.digits, k=text_size))
                journal = f"Auto test #{i} random {random.randint(1, 1000)} {random_text}"

                buffer.write(f"{datestamp}\t{journal}\n")

            buffer.seek(0)

            cursor.copy_expert(
                """
                COPY journals (datestamp, journal)
                FROM STDIN
                WITH (FORMAT text)
                """,
                buffer,
            )

            conn.commit()
            print(f"Inserted {end}/{n} rows")

if __name__ == "__main__":
    generate_and_insert_copy(100000, text_size=10000, batch_size=5000)
    print("Bulk test data inserted with COPY!")
