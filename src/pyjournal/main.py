from src.pyjournal.cli_ui.cli import cli_main


def  handle_generic_exception(e):
    print("Exception: ", e)


def handle_keyboard_interrupt():
    print("\nKeyboard Interrupt")


def handle_value_error():
    print("\nValue Error")


def main():
    try:
        cli_main()  # check cli
    except ValueError:
        handle_value_error()
    except KeyboardInterrupt:
        handle_keyboard_interrupt()
    except Exception as e:
        handle_generic_exception(e)


if __name__ == "__main__":
    main()
