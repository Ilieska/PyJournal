import repositories.datafuncs_journal as repo
import datetime


def timestamp():  # timestamp for funcs
    return datetime.datetime.now().strftime("%A, %d. %B %Y %I:%M%p")


def add_journal(text):
    repo.insert_save_listings(timestamp(), text)


def id_journal_exists(id_journal):
    return repo.id_exists(id_journal)


def get_journal_by_id(id_journal):
    return repo.get_listing_by_id(id_journal)


def print_journal():
    return repo.get_all_listings()


def delete_journal(id_journal):
    return repo.delete_listings(id_journal)


def update_journal(id_journal, new_text):
    used_timestamp = timestamp()  # For the same timestamp for user and databse
    data_to_update = repo.update_listings(used_timestamp, new_text, id_journal)
    return data_to_update

def search_journal(text_to_search):
    return repo.search_in_listings(text_to_search)

#for HTTP, empty list is usually better than a message
#for CLI, a message is helpful
#If there are no rows, repo.get_all_listings() already returns []