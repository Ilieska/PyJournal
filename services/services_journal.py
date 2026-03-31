import repositories.datafuncs_journal as repo
import datetime


def timestamp():  # timestamp for funcs
    return datetime.datetime.now().strftime("%A, %d. %B %Y %I:%M%p")


def add_journal(text):
    repo.insert_save_listings(timestamp(), text)

def id_journal_exists(id_journal):
    return repo.id_exists(id_journal)
    
def print_journal():

    data = repo.get_all_listings()

    if not data:
        return []  # Empty list, there is table with no data

    return data


def delete_journal(id_journal):

    data = repo.get_all_listings()

    if not data:
        return []

    data_to_delete = repo.delete_listings(id_journal)

    return data_to_delete


def update_journal(id_journal, new_text):

    data = repo.get_all_listings()

    if not data:
        return []

    used_timestamp = timestamp()  # For the same timestamp for user and databse
    data_to_update = repo.update_listings(used_timestamp, new_text, id_journal)
    return data_to_update, used_timestamp


def search_journal(text_to_search):

    data = repo.get_all_listings()

    if not data:
        return []

    results = repo.search_in_listings(text_to_search)

    return results
