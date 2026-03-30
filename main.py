import sqlite3
import argparse
import datetime
from database import *
      
create_table_in_db()
 
def not_data():
    print("There is no data")
    return 

#Funcs add, print, delete, update, search
 
def enum_data(data):
    
    if not data:
        return not_data()
    
    for number, (journal_id, datestamp, journal) in enumerate(data, start=1):
        print(f"{number}. [{journal_id}] {datestamp} - {journal}")
        
    return data
        
def add_text(args):
    timestamp = datetime.datetime.now().strftime("%A, %d. %B %Y %I:%M%p")
    insert_save_listings(timestamp, args.text)
    print("Text added.")

def print_text(args):
    data = get_all_listings()
    enum_data(data)
    
    if not data:
        return not_data()
   
    print("Listings printed.") ##??

def delete_text(args):
      
    data = get_all_listings()
    enum_data(data)
    
    choice_row = int(input("Enter row to delete: "))
    
    real_id = data[choice_row-1][0]
    data_to_delete = delete_listings(real_id)
    
    if data_to_delete :
        print("No entry found")
    else:
        print(f"Successfully deleted row number: {choice_row}")
        
def update_text(args):
      
    data = get_all_listings()
    enum_data(data)
    
    if not data:
        return not_data()
    
    choice_row = int(input("Enter row to update: "))
    real_id = data[choice_row-1][0]
    
    new_text = input("Enter new text: ")
    timestamp = datetime.datetime.now().strftime("%A, %d. %B %Y %I:%M%p")
    
    
    data_to_update = update_listings( timestamp, new_text, real_id)
    
    if data_to_update == 0:
        print(f"No row founded: {choice_row}")
    else:
        print(f"List {choice_row} updated successfully at {timestamp}")
    
'''  
def search_text(args):
    
    data = get_all_listings()
    enum_data(data)
    
    if not data:
        return not_data()
    
    text_to_search = input("Enter the text you want to search: ").lower()
        
    
    found = False

    for number, (journal_id, datestamp, journal) in enumerate(data, start=1):
        if text_to_search in journal.lower():
            print(f"{number}. [{journal_id}] {datestamp} - {journal}")
            found = True

    if not found:
        print("Text not found")
'''
def search_text(args):
    text_to_search = input("Enter the text you want to search: ").strip()

    if not text_to_search:
        print("You must enter text.")
        return

    with connect_database() as conn:
        results = search_in_listings(conn, text_to_search)

    if not results:
        return not_data()

    for number, (journal_id, datestamp, journal) in enumerate(results, start=1):
        print(f"{number}. [{journal_id}] {datestamp} - {journal}")

def main():
    
    parser = argparse.ArgumentParser(prog='pyjournal')
    subparsers = parser.add_subparsers(help='command')
    
    #add command 
    parser_add = subparsers.add_parser('add')
    parser_add.add_argument('text', default=None, help='Add text you want')
    parser_add.set_defaults(func=add_text)
    
    #print command 
    parser_print = subparsers.add_parser('print')
    parser_print.set_defaults(func=print_text)
    
    #delete command 
    parser_delete = subparsers.add_parser('delete')
    #parser_add.add_argument('id' , type=int)
    parser_delete.set_defaults(func=delete_text)
   
    #update command 
    parser_update = subparsers.add_parser('update')
    parser_update.set_defaults(func=update_text)
    
    #search command 
    parser_search = subparsers.add_parser('search')
    parser_search.set_defaults(func=search_text)
   
    
    args = parser.parse_args()
    if hasattr(args,'func'):
        args.func(args)
    else:
        parser.print_help()
        

    
def  handle_generic_exception(e):
    print("Exception: ", e)

def  handle_keyboard_interrupt():
    print("\nKeyboard Interrupt")

def  handle_value_error():
    print("\nValue Error")
     
def pyjournal_main():
    try:
        main()
    except ValueError:
        handle_value_error()
    except KeyboardInterrupt:
        handle_keyboard_interrupt()
    except Exception as e :
        handle_generic_exception(e)
   
        
    

if __name__ == "__main__":
    pyjournal_main()
