from cli_ui.cli import cli_main

from repositories.data_connections import create_table_in_db


def handle_generic_exception(e):
    print("Exception: ", e)


def handle_keyboard_interrupt():
    print("\nKeyboard Interrupt")


def handle_value_error():
    print("\nValue Error")


def main():
    try:
        create_table_in_db()  # ensure table exists
        cli_main()  # check cli
    except ValueError:
        handle_value_error()
    except KeyboardInterrupt:
        handle_keyboard_interrupt()
    except Exception as e:
        handle_generic_exception(e)


if __name__ == "__main__":
    main()
