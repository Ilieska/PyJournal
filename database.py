import psycopg2
from pathlib import Path



DATA_FILE = Path("journal.db")


def create_database():
    conn = psycopg2.connect(
        host="localhost",
        database="postgres",
        user="postgres",
        password="asdasd",
        port="5432"
    )
    conn.autocommit = True

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pg_database WHERE datname = %s", ("journals_db",))

    if cursor.fetchone() is None:
        cursor.execute("CREATE DATABASE journals_db")
        print("Database created.")
    else:
        print("Database already exists.")

    cursor.close()
    conn.close()
    
def connect_database():
    return psycopg2.connect(
        host="localhost",
        database="postgres",
        user="postgres",
        password="asdasd",
        port="5432"
    )


def create_table_in_db():
    conn = connect_database()
    
    cursor = conn.cursor() #create cursor
    cursor.execute("""--sql
        CREATE TABLE IF NOT EXISTS journals (
        index_journal SERIAL PRIMARY KEY,
        datestamp TEXT,
        journal TEXT
    )""") 
    
    conn.commit() #Commit our command
    conn.close() #Close connection
    
def get_all_listings():
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM journals")
        data = cursor.fetchall()
        return data
    
def insert_save_listings(datestamp , journal):
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO journals (datestamp, journal) VALUES (%s,%s)", 
            (datestamp , journal))
        #conn.commit()
'''
def id_exists(choice_id):
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM journals WHERE index_journal = %s",
            (choice_id,)
        )
        return cursor.fetchone() is not None'''       


def delete_listings(choice_id):
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM journals WHERE index_journal = %s" ,
            (choice_id,))
        conn.commit()

def update_listings(datestamp , journal, id ):
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute("""
                       UPDATE journals
                       SET datestamp = %s, journal = %s
                       WHERE index_journal = %s
                       """,(datestamp,journal,id))
        conn.commit()
        print("Rows affected:", cursor.rowcount)
        
def search_in_listings(con, search_text):
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT index_journal, datestamp, journal
            FROM journals
            WHERE journal ILIKE %s
            ORDER BY index_journal
            """,
            (f"%{search_text}%",)
        )
        results = cursor.fetchall()
        return results