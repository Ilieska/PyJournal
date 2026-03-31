from repositories.datafuncs_journal import *
import datetime


def timestamp():  # timestamp for funcs
    return datetime.datetime.now().strftime("%A, %d. %B %Y %I:%M%p")


def add_journal(text):
    insert_save_listings(timestamp(), text)


def print_journal():

    data = get_all_listings()

    if not data:
        return []  # Empty list, there is table with no data

    return data


def delete_journal(id_journal):

    data = get_all_listings()

    if not data:
        return []

    data_to_delete = delete_listings(id_journal)
    
    return data_to_delete


def update_journal(id_journal, new_text):

    data = get_all_listings()

    if not data:
        return []
    
    used_timestamp = timestamp() # For the same timestamp for user and databse
    data_to_update = update_listings(used_timestamp, new_text, id_journal)
    return data_to_update, used_timestamp



def search_journal(text_to_search):

    data = get_all_listings()

    if not data:
        return []

    results = search_in_listings(text_to_search)

    return results
