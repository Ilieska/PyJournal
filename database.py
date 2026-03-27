import sqlite3
from pathlib import Path

DATA_FILE = Path("journal.db")

    
def connect_database():
    return sqlite3.connect(DATA_FILE)

def create_table_in_db():
    conn = connect_database()
    
    cursor = conn.cursor() #create cursor
    cursor.execute("""--sql
        CREATE TABLE IF NOT EXISTS journals (
        index_journal INTEGER PRIMARY KEY,
        datestamp TEXT,
        journal TEXT
    )""") #Sqlite datatypes: NULL,INTEGER,REAL,TEXT,BLOB ??DATE
    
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
            "INSERT INTO journals (datestamp, journal) VALUES (?,?)", 
            (datestamp , journal))
        conn.commit()
'''
def id_exists(choice_id):
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM journals WHERE index_journal = ?",
            (choice_id,)
        )
        return cursor.fetchone() is not None'''       


def delete_listings(choice_id):
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM journals WHERE index_journal = ?" ,
            (choice_id,))
        conn.commit()

def update_listings(datestamp , journal, id ):
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute("""
                       UPDATE journals
                       SET datestamp = ?, journal = ?
                       WHERE index_journal = ?
                       """,(datestamp,journal,id))
        conn.commit()
        print("Rows affected:", cursor.rowcount)
        
def search_in_listings(search_text):
   
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM journals WHERE journal LIKE ?",
            (f"%{search_text}%",))
        data = cursor.fetchall()
        return data