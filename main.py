"""
main.py - Command-line menu for the Blockchain Demo Using Linked Lists
CS455-A Data Structures & Algorithms - Final Project
Authors: Emirlan Turgunbaev and Amina Kaiyrbek

Run with:   python3 main.py

The menu functions take ``input_func`` and ``output_func`` parameters so the
automated tests can feed in pretend keyboard input. During normal use they
are simply Python's built-in input() and print().
"""

from blockchain import Blockchain

MENU_TEXT = """
--------------------------------------------
   BLOCKCHAIN DEMO  (Singly Linked List)
--------------------------------------------
  1. Add Block
  2. Display Blockchain
  3. Validate Blockchain
  4. Tamper With a Block (Demo)
  5. Reset Demo / Restore Valid Chain
  6. Exit
--------------------------------------------"""

VALID_CHOICES = {1, 2, 3, 4, 5, 6}


def parse_menu_choice(text):
    """Turn the user's typed text into a menu number 1-6, or None if invalid."""
    if text is None:
        return None
    text = text.strip()
    if not text.isdigit():
        return None
    number = int(text)
    if number in VALID_CHOICES:
        return number
    return None


def handle_add_block(chain, input_func=input, output_func=print):
    data = input_func("Enter data for the new block: ")
    try:
        block = chain.add_block(data)
    except ValueError as error:
        output_func("Error: {} Block was NOT added.".format(error))
        return False
    output_func("Block #{} added. Its hash starts with {}...".format(
        chain.size - 1, block.hash[:12]))
    return True


def handle_validate(chain, output_func=print):
    output_func("Validating: walking from the LATEST block back to GENESIS...")
    is_valid, messages = chain.validate_chain()
    for line in messages:
        output_func("  " + line)
    return is_valid


def handle_tamper(chain, input_func=input, output_func=print):
    output_func("WARNING: This option is INTENTIONALLY INSECURE.")
    output_func("It changes a block's data WITHOUT recalculating its hash,")
    output_func("only to show that validation can detect the change.")

    if chain.size < 2:
        output_func("There are no blocks to tamper with yet. Add a block first.")
        return False

    last_index = chain.size - 1
    text = input_func("Block number to tamper with (1-{}): ".format(last_index))
    text = text.strip() if text is not None else ""
    if not text.isdigit() or not (1 <= int(text) <= last_index):
        output_func("Invalid block number. Please enter a number from 1 to {}.".format(
            last_index))
        return False
    index = int(text)

    new_data = input_func("New (fake) data for Block #{}: ".format(index))
    if new_data is None or new_data.strip() == "":
        output_func("Error: Data cannot be empty. Nothing was changed.")
        return False

    old_data = chain.tamper_with_block(index, new_data.strip())
    output_func("Block #{} data changed from {!r} to {!r}.".format(
        index, old_data, new_data.strip()))
    output_func("The stored hash was NOT updated. Now choose 3 to validate.")
    return True


def handle_reset(chain, output_func=print):
    chain.reset()
    output_func("Demo reset: a fresh, valid chain with only the genesis block.")


def run_menu(chain=None, input_func=input, output_func=print):
    """Main menu loop. Returns the chain when the user chooses Exit."""
    if chain is None:
        chain = Blockchain()

    output_func("Welcome! A new chain was created with a genesis block.")
    while True:
        output_func(MENU_TEXT)
        try:
            raw = input_func("Choose an option (1-6): ")
        except EOFError:
            output_func("\nInput ended. Goodbye!")
            return chain

        choice = parse_menu_choice(raw)
        if choice is None:
            output_func("Invalid choice. Please type a number from 1 to 6.")
        elif choice == 1:
            handle_add_block(chain, input_func, output_func)
        elif choice == 2:
            output_func(chain.format_chain())
        elif choice == 3:
            handle_validate(chain, output_func)
        elif choice == 4:
            handle_tamper(chain, input_func, output_func)
        elif choice == 5:
            handle_reset(chain, output_func)
        elif choice == 6:
            output_func("Goodbye!")
            return chain


if __name__ == "__main__":
    try:
        run_menu()
    except KeyboardInterrupt:
        print("\nProgram stopped. Goodbye!")
