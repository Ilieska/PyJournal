import argparse
import src.pyjournal.services.services_journal as service


def not_data():
    print("There is no data")


def enum_data(data):

    if not data:
        return not_data()

    for number, (journal_id, datestamp, journal) in enumerate(data, start=1):
        print(f"{number}. [{journal_id}] {datestamp} - {journal}")

    return data


# Funcs add, print, delete, update, search


def add_text(args):
    service.add_journal(args.text)
    print("Text added.")


def print_text(args):

    data = service.print_journal()
    enum_data(data)

    print("Listings printed.")


def delete_text(args):

    data = service.print_journal()

    if not data:
        return not_data()

    enum_data(data)

    id_journal = int(input("Enter ID to delete: "))

    if not service.id_journal_exists(id_journal):
        print(f"No ID founded: {id_journal}")
        return

    data_to_delete = service.delete_journal(id_journal)

    if data_to_delete:
        print(f"Successfully deleted id number: {id_journal}")


def update_text(args):

    data = service.print_journal()

    if not data:
        return not_data()

    enum_data(data)

    id_journal = int(input("Enter ID to update: "))

    if not service.id_journal_exists(id_journal):
        print(f"No ID founded: {id_journal}")
        return

    new_text = input("Enter new text: ")
    data_to_update, used_timestamp = service.update_journal(id_journal, new_text)

    if data_to_update:
        print(f"List {id_journal} updated successfully at {used_timestamp}")


def search_text(args):

    data = service.print_journal()

    if not data:
        return not_data()

    text_to_search = input("Enter the text you want to search: ")
    results = service.search_journal(text_to_search)

    if not results:
        print(f"Text not found")

    enum_data(results)


def cli_main():

    parser = argparse.ArgumentParser(prog="pyjournal")
    subparsers = parser.add_subparsers(help="command")

    # add command
    parser_add = subparsers.add_parser("add")
    parser_add.add_argument("text", default=None, help="Add text you want")
    parser_add.set_defaults(func=add_text)

    # print command
    parser_print = subparsers.add_parser("print")
    parser_print.set_defaults(func=print_text)

    # delete command
    parser_delete = subparsers.add_parser("delete")
    # parser_add.add_argument('id' , type=int)
    parser_delete.set_defaults(func=delete_text)

    # update command
    parser_update = subparsers.add_parser("update")
    parser_update.set_defaults(func=update_text)

    # search command
    parser_search = subparsers.add_parser("search")
    parser_search.set_defaults(func=search_text)

    args = parser.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()
