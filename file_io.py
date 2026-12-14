import csv
from datetime import datetime
from pathlib import Path

# contants
DATA_DIR = Path(__file__).resolve().parent / "data"
INVENTORY_FILE = DATA_DIR / "records.csv"
INVENTORY_FIELDS = ["asset_tag", "item", "category", "condition", "status"]
BORROWINGS_FILE = DATA_DIR / "borrowings.csv"
ACCOUNTS_FILE = DATA_DIR / "staff_accounts.csv"
MISSING_FILE = DATA_DIR / "missing_requests.csv"
LOG_FILE = DATA_DIR / "activity_log.txt"
BORROWING_FIELDS = [
    "uid",
    "asset_tag",
    "item",
    "borrower_id",
    "borrower_name",
    "group",
    "borrowed_at",
    "returned_at",
    "return_condition",
    "status",
]
ACCOUNT_FIELDS = ["username", "salt", "password_hash"]
MISSING_FIELDS = ["item_name", "times_requested", "last_requested"]
TABLES = {
    "items": (INVENTORY_FILE, INVENTORY_FIELDS, "asset_tag", ("condition",)),
    "borrowings": (BORROWINGS_FILE, BORROWING_FIELDS, "uid", ()),
    "accounts": (ACCOUNTS_FILE, ACCOUNT_FIELDS, "username", ()),
    "missing": (MISSING_FILE, MISSING_FIELDS, "item_name", ("times_requested",)),
}  # THE KEYS ARE ALSO THE NAME OF OUR FILES


def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# save_table/save_all/load_table/load_all-----------------------------------------------------------
def backup_damaged_file(
    path,
):  # this part will only be triggered when something changed inside the csv files.
    """
    One of the easiest way this could be triggered if the headers for the csv files is different to what the readers and writers is expecting them too,
    """
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = path.with_name(f"{path.name}.{stamp}.bak")
    try:
        backup.write_bytes(path.read_bytes())
    except OSError:
        return None
    return backup.name


def load_table(
    path, fields, key_field, int_fields
):  # returns to load_all. this is only a helper function
    """
    path = the directory or the file location of the file
    fields = the header of the table
    key_field = are the aasset_tag, uid, username. This are basically our unique indetifier
    int_fields = are only applicable to inventory. This are the  condition of the items
    """
    records = {}
    try:
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != fields:
                raise ValueError("the header of the file is not what was expected")
            for line_number, row in enumerate(
                reader, start=2
            ):  # we start at two so that the header won't get read
                # the loop valuable row will also recieve a dictionary
                if None in row or None in row.values():
                    raise ValueError(
                        f"line {line_number} has the wrong number of columns or does not have any value"
                    )

                for (
                    column
                ) in (
                    int_fields
                ):  # remember that the int_field is the condition of the item when inventory gets called, else none
                    try:
                        row[column] = int(
                            row[column]
                        )  # this convers the str value inside the dict to int
                    except ValueError:
                        raise ValueError(
                            f"line {line_number}: {row[column]} in {column} is not a whole number"
                        ) from None
                key = row[key_field]
                if (
                    not key or key in records
                ):  # this does not allow duplicate key inside
                    raise ValueError(
                        f"line {line_number}: missing or reapeated {key_field} '{key}'"
                    )
                records[key] = dict(row)
    except FileNotFoundError:
        return (
            {},
            "missing",
            f"No File '{path.name}' found. Starting empty.",
        )  # you'll see this when the csv does not have any value
    except (ValueError, csv.Error, OSError) as err:
        backup = backup_damaged_file(path)
        saved = f" A copy was kept as {backup}." if backup else ""
        return (
            {},
            "damage",
            (
                f"'{path.name}' is damaged ({err}).{saved} "
                "Starting with an empty list."
            ),
        )
    return records, "ok", None


def save_table(
    path, fields, records
):  # doesn't really return anything. Just save the files.THIS IS ONLY A SIDE EFFECT FUNCTION
    """ALWAYS MAKE A TEMP FILE FIRST WHEN CHANGING DATA INSIDE AN ITERABLE BECAUSE I LEARNED THAT EDITING THE ACTUAL DATA WILL CREATE SOME ERRORS"""

    temp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(temp, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file, fieldnames=fields
            )  # the fieldnames just tells the function what to expect as the header
            writer.writeheader()  # the part that actually write the header row
            for record in records.values():
                writer.writerow(record)
        temp.replace(path)
    except OSError as error:  # will run when file not found
        try:
            temp.unlink(missing_ok=True)  # does not leave half-written files
        except OSError:
            pass
        return (
            f"Could not save '{path.name}' ({error.strerror or error}). "
            "Close it in other programs, such as Excel, and try again."
        )
    return None


def load_all():
    data, notes = {}, []
    for name, (path, fields, key, ints) in TABLES.items():
        records, status, message = load_table(path, fields, key, ints)
        data[name] = records
        if status == "damage":
            notes.append((message, "bold red"))
        if status == "missing" and name == "items":
            notes.append((message, "yellow"))
    return (
        data,
        notes,
    )  # the notes you'll see are the one that appear at the very start of the program
    # if no error then there are no notes


def save_all(data):  # saves the current data loaded
    errors = []
    for name, (path, fields, _key, _ints) in TABLES.items():
        error = save_table(
            path, fields, data[name]
        )  # will only recieves a value when an error is triggered inside save_table
        if error:
            errors.append(error)
    return errors  # will only return an error when save_table returns something, else it only saves the file


def log_event(
    action, **details
):  # **details is a kwarg, hence it could take as much value and we only need to unpack it

    pairs = " ".join(
        f"{key} = {str(value).replace(' ', '_')}" for key, value in details.items()
    )
    line = f"{now_text()} | {action} {pairs}".rstrip()
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as file:
            file.write(line + "\n")
    except OSError:
        pass


def read_log():
    try:
        with open(LOG_FILE, encoding="utf-8") as file:
            return [
                line.rstrip("\n") for line in file
            ]  # This returns the log in a list
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError):
        return [
            "The activity log cannot be read. It must haver been encoded in another format"
        ]
