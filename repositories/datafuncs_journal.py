from .data_connections import *


def get_all_listings():

    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM journals")
        data = cursor.fetchall()
        return data


def get_listing_by_id(id_journal):
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM journals WHERE id_journal = ?", (id_journal,))
        return cursor.fetchone()


def insert_save_listings(datestamp, journal):

    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO journals (datestamp, journal) VALUES (?,?)",
            (datestamp, journal),
        )
        conn.commit()
    return get_listing_by_id(cursor.lastrowid)


def id_exists(id_journal):
    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM journals WHERE id_journal = ?", (id_journal,))
        return cursor.fetchone() is not None


def delete_listings(choice_id):

    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM journals WHERE id_journal = ?", (choice_id,))
        conn.commit()
        return cursor.rowcount


def update_listings(datestamp, journal, id_journal):

    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
                       UPDATE journals
                       SET datestamp = ?, journal = ?
                       WHERE id_journal = ?
                       """,
            (datestamp, journal, id),
        )
        conn.commit()
        return get_listing_by_id(id_journal)


def search_in_listings(search_text):

    with connect_database() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM journals WHERE journal LIKE ?", (f"%{search_text}%",)
        )
        return cursor.fetchall()
