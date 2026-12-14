import re
import difflib
import getpass
import hashlib
import hmac
import secrets
from display import show, clear_screen, banner, panel
from file_io import load_all, save_all, log_event, read_log, now_text

MAX_ATTEMPTS = 3
PASSWORD_MIN_LENGTH = 8
PBKDF2_ROUNDS = 200_000
RECENT_LOG_LINES = 30

AVAILABLE = "AVAILABLE"
BORROWED = "BORROWED"
MAINTENANCE = "MAINTENANCE"
PENDING = "PENDING_EVALUATION"
RETURNED = "RETURNED"

ITEM_STATUSES = (AVAILABLE, BORROWED, MAINTENANCE, PENDING)
STAFF_SETTABLE = (AVAILABLE, MAINTENANCE)
STATUS_STYLES = {
    AVAILABLE: "green",
    BORROWED: "yellow",
    MAINTENANCE: "red",
    PENDING: "magenta",
    RETURNED: "green",
}

REPAIR_BELOW = 50
UID_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no look-alike characters
UID_LENGTH = 6
UID_EXAMPLE = "LAB-7K3M9Q"

# Regular expressions, used with re.fullmatch()
ASSET_TAG_PATTERN = re.compile(r"[A-Z]{2,4}-\d{3}")
ITEM_NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9 /().+-]{1,39}")
BORROWER_ID_PATTERN = re.compile(r"[A-Z0-9][A-Z0-9-]{3,19}")
PERSON_NAME_PATTERN = re.compile(r"[A-Za-zÑñ][A-Za-zÑñ .'-]{1,59}")
USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_]{3,20}")
UID_PATTERN = re.compile(f"LAB-[{UID_ALPHABET}]{{{UID_LENGTH}}}")
CONDITION_LABELS = ((90, "EXCELLENT"), (70, "GOOD"), (50, "FAIR"), (0, "POOR"))
CATEGORIES = ("PERIPHERAL", "COMPONENT", "COMPUTER_UNIT")
CATEGORY_CHOICES = {str(n): name for n, name in enumerate(CATEGORIES, 1)}

BORROWER_GROUPS = {"1": "ADMIN/STAFF", "2": "INSTRUCTOR/ORG", "3": "STUDENT"}
GROUP_ACCESS = {group: set(CATEGORIES) for group in BORROWER_GROUPS.values()}


# input helpers----------------------------------------------------------------------------------------------------------------------------------
def pause():
    """
    this part isn't really necesaary but I still put it anyway since I want to have
    a like a brief period for th ecli to breath and read the contents currently desplayed at the cli
    """
    input("\nDone reading?? Press Enter to continue..........")


def first_run_setup(data):
    clear_screen()
    banner("FIRST RUN")
    show("No staff account exist yet. Create the administrator account.")
    create_account(data, "SETUP")
    """NEED TO DO THIS LATER"""
    pause()


def ask_text(
    prompt,
    pattern=None,
    upper=False,
    allow_blank=False,
    error="That is not in the right format",
):
    while True:
        text = " ".join(input(prompt).split())
        if upper:
            text = text.upper()
        if not text:
            if allow_blank:
                return ""
            show("' ' This is not a valid input.", "red")
            continue
        if pattern is not None and not pattern.fullmatch(text):
            show(f" {error}. You must follow the pattern", "red")
            continue
        return text


def ask_number(prompt, kind=int, minimum=0, maximum=None):
    while True:
        try:
            value = kind(input(prompt).strip())
        except ValueError:
            show(
                f" Please enter a valid input. Input should be {kind.__name__}.", "red"
            )
            continue #fix
        if value < minimum:
            show(f" The value must be at least {minimum}.", "red")
            continue
        if maximum is not None and value > maximum:
            show(f"the value must be at most {maximum}.", "red")
            continue
        return value


def ask_yes_no(prompt):
    while True:
        answer = input(f"{prompt}[y/n]: ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        show(
            " Please enter a valid answer. Answer would either be ['y','yes'] or ['n','no']"
        )


def ask_limited(prompt, check, attempts=MAX_ATTEMPTS):
    text = ""
    for attempt in range(1, attempts + 1):
        text = " ".join(input(prompt).split())
        try:
            return (
                check(text),
                text,
            )  # return ["TAG001", "TAG003"], "Mouse" <- example on what it could return
            # check is a function, and typcially
        except ValueError as error:
            left = attempts - attempt
            tail = f" ({left}) attemp(s) left" if left else "..."
            show(f" {error}{tail}", "red")
    return None, text


def ask_password(prompt):
    # ask for the password
    return getpass.getpass(prompt)


def ask_new_password():
    while True:
        first = ask_password("New password: ")
        if len(first) < PASSWORD_MIN_LENGTH or not first.strip():
            show(f"  Use at least {PASSWORD_MIN_LENGTH} characters.", "red")
            continue
        if first != ask_password("Confirm passowrd: "):
            show(f" The passowrd sdo not match.", "red")
            continue
        return first


def ask_choice(prompt, options):
    for key, label in options.items():
        show(f"[{key}] {label}")
    while True:
        choice = input(prompt).strip()
        if choice in options:
            return choice
        show(f"Please choose one of: {" ". join(options)}.", "red")


# - check helpers ----------------------------------------------------------------------------------------------------
def find_unit(items, text):
    # this functions returns the tag of the item.  It sorth of sort the items by its name and return the requested item
    wanted = text.lower()
    if not wanted:
        raise ValueError(
            "PLease type the name of the equipment. Make sure input is not blank or a whitespace"
        )
    tags = sorted(
        tag
        for tag, record in items.items()
        if wanted in (record["item"].lower(), tag.lower())
    )
    # the if statement inside the list comprehension sorth of function like a gate where if the asset tag and equipment name match then it will get the value

    if tags:
        return tags
    names = {record["item"].lower(): record["item"] for record in items.values()}
    close = difflib.get_close_matches(wanted, list(names), n=1)
    hint = f"Did you mean '{names[close[0]]}'?'" if close else ""
    raise ValueError(f"'{text}' is not in the inventory. {hint}")


def lookup_borrowing(borrowings, text):
    # lookup_borrowing validates the uid
    uid = text.upper()
    if not UID_PATTERN.fullmatch(uid):
        raise ValueError(f"That is not a valid UID (example: {UID_EXAMPLE})")
    record = borrowings.get(uid)
    if record is None:
        raise ValueError("No borrowing was found for that UID.")
    if record["status"] == RETURNED:
        raise ValueError("That UID has already been returned.")
    if record["status"] == PENDING:
        raise ValueError("That return is waiting for staff evaluation.")
    return record


def check_return_item(record, text):
    # this function confirm the type equipment is the one borrowed under the UID
    wanted = text.lower()
    if wanted not in (record["item"].lower(), record["asset_tag"].lower()):
        raise ValueError(f"That is not the equipment borrowed under this UID")
        # except will be triggerred at ask_limited
    return True


# data-helper ----------------------------------------------------------------------------------------------------
def condition_label(percent):
    for minimum, label in CONDITION_LABELS:
        if percent >= minimum:
            return label
    return CONDITION_LABELS[-1][1] #fix


def average(*values):
    return sum(values) / len(values) if values else 0.0


def count_by(records, fields):
    count = {}
    for record in records:
        count[record[fields]] = count.get(record[fields], 0) + 1
    return count


def new_uid(borrowings):
    while True:
        code = "".join(
            secrets.choice(UID_ALPHABET) for _ in range(UID_LENGTH)
        )  # it first check the range then the second part that works here would be the secret.join part.
        # every iteration there generate a randomly generated char which are based from UID_ALPHABET
        if f"LAB-{code}" not in borrowings:
            return f"LAB-{code}"


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
        # without salt hashing process produces the same hash for both password
        """Without salt then values that are the same would have the same hash value"""
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ROUNDS
    )
    return salt, digest.hex()


def password_matches(password, account):
    """Check a typed password against a stored account."""
    _salt, digest = hash_password(password, account["salt"])
    return hmac.compare_digest(digest, account["password_hash"])


def finish_return(data, record, percent):
    """COMPLETE A RETURN FLOW. CLOSE THE LOAN, THEN UPDATE THE EQUIPMENT

    used both by borrower's reutrn and by the staff evaluation
    """
    item = data["items"].get(record["asset_tag"])  # should be items not item
    record["returned_at"] = record["returned_at"] or now_text()
    record["return_condition"] = str(percent)
    record["status"] = RETURNED

    if item is None:  # only triggered when data file was edited
        return "REMOVED"
    item["condition"] = percent
    item["status"] = AVAILABLE if percent >= REPAIR_BELOW else MAINTENANCE
    return item["status"]


def record_missing(data, text):
    # since this will only be triggered if a specific condition is triggered then I don't think there would be any problem
    # in the data that would be process here.
    # if you'll notice this part doesn't have the tags of the the item since the tag doesn't exist hence this function is activated
    name = text.casefold()
    if not ITEM_NAME_PATTERN.fullmatch(name):
        return
    entry = data["missing"].setdefault(
        name, {"item_name": name, "times_requested": 0, "last_requested": ""}
    )
    entry["times_requested"] += 1
    entry["last_requested"] = now_text()
    log_event("MISSING_ITEM", name=name)


def persist(data):
    error = save_all(data)
    for message in error:
        show(f" {message}", "bold red")


def parse_condition(text):
    """ "this part of the code only converts the condition inputed to int"""
    cleaned = text.replace("%", "").strip()
    try:
        value = int(cleaned)
    except ValueError:
        raise ValueError(
            "Enter the condition as a number from 0 to 100, for example 85."
        ) from None
    else:
        if not 0 <= value <= 100:
            raise ValueError(f"{value} should be from 0 to 100")
        return value


def ask_condition(prompt):
    while True:
        try:
            return parse_condition(input(prompt))
        except ValueError as error:
            show(f" {error} ", "red")


def check_name_category(items, name, category, ignore_tag=""):
    for (
        tag,
        record,
    ) in items.items():  # hmm what happens here is it scans if the category of
        if (
            tag != ignore_tag and record["item"].lower() == name.lower()
        ):  # this part check if the item already exist so we can norrow down in the next line if it has the same category or not. If true then it will be written to that category, else it will raise an error.
            if (
                record["category"] != category
            ):  # error hanlding. If true then will raise an error
                raise ValueError(
                    f"{record["item"]} unit are used in another category. Try inputing it to another category"
                )  # i want to make a search function here to find out what category the item is under
            return record["item"]  # else it returns the units spelling of the name
    return name  # if it does not detect anything inside the nested code, then it will return what the user has type, perhaps because the item does not exist yet


def lab_is_open(state):
    if state["lab_open"]:
        return True
    show("The laboratory is currently closed. Plase see the staff.", "yellow")
    return False


# flow---table display---------------------------------------------------------------------------------------------------------------------------------------------------------
def show_inventory(
    records,
):  # this part is responsible for displaying our inventory. But I think I this function will only work for the admin side since there are so much data to be shown
    """Print equipment as an aligned table with row numbers."""
    if not records:
        show("  No equipment to show.", "yellow")
        return
    header = (
        f"{'#':<4}{'Tag':<9}{'Equipment':<20}{'Category':<15}"
        f"{'Cond.':>6}  {'Status':<20}"
    )
    show(header, "bold")
    show("-" * len(header))
    for number, tag in enumerate(sorted(records), start=1):
        record = records[
            tag
        ]  # will iterate on each tag row, hence we'll need this to not show all the items inside the dict at once
        show(
            f"{number:<4}{tag:<9}{record['item']:<20.19}"
            f"{record['category']:<15}{record['condition']:>5}%  "
            f"{record['status']:<20}",
            STATUS_STYLES.get(record["status"], ""),
        )  # this is the part that actually show the data. This is possible since there's a for loop which allows us to see the items row by row
    show(f"\n{len(records)} record(s).")


def show_borrowings(records):  # record will base on those who call this function
    """when view_borrowing call this function, the data came from the lambda function that is dyanmic
    and will depend on the choice(which will theen be used by wanted to determine which item to show) the user pick
    """
    """Print loan as an aligned table with row numbers"""
    # this part will show a list of records depending on who calls for this function
    if not records:
        show(" No borrowing records to show.", "yellow")
        return
    header = (
        f"{'#':<4}{'UID':<12}{'Tag':<9}{'Equipment':<18}"
        f"{'Borrower':<20}{'Borrowed':<17}{'Cond.':>6}  "
        f"{'Status':<20}"
    )
    show(header, "bold")
    show("-" * len(header))
    ordered = sorted(
        records.values(), key=lambda rec: rec["borrowed_at"]
    )  # will sort it by date
    for number, record in enumerate(ordered, start=1):
        condition = (
            f"{record["return_condition"]}%" if record["return_condition"] else "-"
        )
        show(
            f"{number:<4}{record['uid']:<12}{record['asset_tag']:<9}"
            f"{record['item']:<18.17}{record['borrower_name']:<20.19}"
            f"{record['borrowed_at'][:16]:<17}{condition:>6}  "
            f"{record['status']:<20}",
            STATUS_STYLES.get(record["status"], ""),
        )
    show(f"\n{len(ordered)} record(s)")


def report_line(label, value):
    # sort of function like a print statement
    """Print one aligned 'label': 'value' line of the report"""
    show(f"{label:<24}: {value}")


def show_available(items):
    groups = {}
    for record in items.values():
        if record["status"] == AVAILABLE:
            entry = groups.setdefault(record["item"], [record["category"], 0])
            """
            record["item"] → the dictionary key (equipment name).
            record["category"] → retrieves the equipment's category.
            0 → default starting count if that equipment name hasn't been added to groups yet.
            
            """
            entry[1] += 1
    if not groups:
        show(
            "Nothing is available to borrow right now. Plase come back later.",
            "yellow",
        )
        return 0

    show("Available equipment right now:", "bold")
    header = f"{'#':<4}{'Equipment':<22}{'Category':<16}{'Free':>6}"
    show(header, "bold")
    show("-" * len(header))
    for number, name in enumerate(sorted(groups, key=str.casefold), start=1):
        category, count = groups[name]
        show(f"{number:<4}{name:<22.21}{category:<16}{count:>6}", "green")
    show("")
    return len(groups)


# flow---borrow and return ---------------------------------------------------------------------------------------------------------------------------------------------------------


def borrow_equipment(data, state):
    """
    WHAT EVER ITEM TAG IS IN FIRST THAT WILL BE THE ONE THAT'S GOING TO BE GIVEN TO THE USER
    """
    if not lab_is_open(state):
        return
    items = data["items"]
    if not show_available(items):
        return
    tags, typed = ask_limited(
        "Equipment to borrow: ", lambda text: find_unit(items, text)
    )
    # th find_unit returns the tag of the item, it will also include the tag of those who share a similar name
    # all the process will happen inside the ask_limited, find_units only works as a helper function here
    # tags may also return group of tags

    if tags is None:
        record_missing(data, typed)
        persist(data)
        show(
            "Too many unknown names. Ask the staff what is available or look at the list.",
            "yellow",
        )
        return
        """This is the part of the code that will add items inside the missing_requests csv. record_missing is responsible for writing the item"""
    name = items[tags[0]]["item"]
    category = items[tags[0]]["category"] #this part would then return item inside the dict 
    show(f"\nFound: {name} ({category})")

    group = BORROWER_GROUPS[ask_choice("Who is borrowing: ", BORROWER_GROUPS)]
    if category not in GROUP_ACCESS[group]:
        show(f"{group} users cannot borrow {category} equipment.", "red")
        return
    borrower_name = ask_text(
        "Full name: ",
        PERSON_NAME_PATTERN,
        error="Use letters, spaces, and special characters like . ' -",
    )

    borrower_id = ask_text(
        "ID number: ",
        BORROWER_ID_PATTERN,
        upper=True,
        error="Use 4-20 letters, digits or hyphens",
    )

    holding = [
        rec
        for rec in data["borrowings"].values()
        if rec["borrower_id"] == borrower_id
        and rec["item"].lower() == name.lower()
        and rec["status"] in (BORROWED, PENDING)
    ]

    if holding:
        show(
            f"You are already borrowing {name} (UID {holding[0]["uid"]}). Return the item your borrowed first.",
            "red",
        )
        return
    free = [tag for tag in tags if items[tag]["status"] == AVAILABLE]
    if not free:
        show(
            f"All {name} units are currently borrowed or unavailable.\n"
            "Please come back later, or when the item has been returned.",
            "yellow",
        )
        return
    tag = free[0]
    uid = new_uid(data["borrowings"])
    data["borrowings"][uid] = {
        "uid": uid,
        "asset_tag": tag,
        "item": name,
        "borrower_id": borrower_id,
        "borrower_name": borrower_name,
        "group": group,
        "borrowed_at": now_text(),
        "returned_at": "",
        "return_condition": "",
        "status": BORROWED,
    }
    items[tag]["status"] = BORROWED
    persist(data)
    log_event("BORROW", uid=uid, tag=tag, borrower=borrower_id, group=group)
    panel(
        f"UID       : {uid}\nEquipment : {name} ({tag})\n"
        f"Borrower  : {borrower_name}\nDate      : {now_text()}",
        title="BORROWED",
        style="green",
    )
    show("Keep your UID. You need it to return the equipment.", "bold")


def return_equipment(data, state):  # need to restury this
    if not lab_is_open(state):
        return
    record, _typed = ask_limited(
        "Enter your UID: ", lambda text: lookup_borrowing(data["borrowings"], text)
    )
    # just like from other function  the labda function returns a singular or a set of uid then ask_limited wou would assig them to the check function

    if record is None:
        show("Too many invalid UID. Plase check it and try again.", "yellow")
        return

    show(f"\nBorrowed: {record["item"]} ({record["asset_tag"]})")
    confirmed, _typed = ask_limited(
        "Which equipment are you returning? ",
        lambda text: check_return_item(record, text),
    )
    # record will be in dict form since lookup_borrowing will get data from data["barrowing"] and lookup_borrowing will look for the row of a specific tag and returns that
    if confirmed is None:
        show("The equipment does not match this UID. PLease see the staff.")
        return
    percent, _typed = ask_limited("Condition of the equipment ", parse_condition)
    # LAMBDA FUNCTION REMOVED
    if percent is None:
        record["returned_at"] = now_text()
        record["status"] = PENDING
        item = data["items"].get(record["asset_tag"])
        if item is not None:
            item["status"] = PENDING
        persist(data)
        log_event("RETURN_PENDING", uid=record["uid"], tag=record["asset_tag"])
        show(
            "The condition could not be entered. The equipment is marked "
            "PENDING EVALUATION and a staff member will assess it.",
            "yellow",
        )
        return
    status = finish_return(data, record, percent)
    # finish_return is also responsible for updating the condition of the item. from  the recordings for "borrowing" file down to the "record" list
    persist(data)
    log_event(
        "RETURN",
        uid=record["uid"],
        tag=record["asset_tag"],
        condition=percent,
        status=status,
    )
    label = condition_label(percent)
    show(f"Returned in {label} condition ({percent}%). Thank you!", "green")
    if status == MAINTENANCE:
        show(
            "It needs inspection or repair. Items will be temporarily unavailable ",
            "yellow",
        )


# flow---staff---------------------------------------------------------------------------------------------------------------------------------------------------------


def view_inventory(data, _state):  # this will be called by the staff_menu
    show_inventory(data["items"])


def staff_login(accounts):
    for _attempt in range(MAX_ATTEMPTS):
        username = ask_text("Username (Enter to go back): ", allow_blank=True).lower()
        if not username:
            return None
        password = ask_password("Password: ")
        account = accounts.get(username)
        if account is not None and password_matches(password, account):
            log_event("LOGIN", user=username)
            return username
        show(" Invalid username or password.", "red")
        log_event("LOGIN_FAILED", user=username[:20])
    show("Too many failed attempts.", "yellow")
    return None


def create_account(data, by):
    # this will run when we want to make an account. will be triggered inside the staff menu

    while True:  # this will serve as input handling
        username = ask_text(
            "New username: ", USERNAME_PATTERN, error="Use 3-20 letters, digits or _."
        ).lower()
        if username not in data["accounts"]:
            break
        show(" The username is alread Taken.", "red")
    salt, digest = hash_password(ask_new_password())
    data["accounts"][username] = {
        "username": username,
        "salt": salt,
        "password_hash": digest,
    }
    persist(data)
    log_event("ACCOUNT_CREATE", user=username, by=by)
    show(f"Staff account '{username}' created.", "green")


def set_lab(state, is_open):  # is  what change the status of the lab
    word = "OPEN" if is_open else "CLOSED"
    if state["lab_open"] == is_open:
        show(f"The lab is already {word}.", "yellow")
        return
    state["lab_open"] = is_open
    log_event(f"LAB_{word}", by=state["user"])
    detail = "enabled" if is_open else "disabled"
    show(f"The lab is now {word}. Borrowing and returning are {detail}", "green")


def staff_console(data, state):
    show("staff login")
    user = staff_login(data["accounts"])
    if user is None:
        return
    state["user"] = user
    try:
        run_menu(
            "STAFF",
            STAFF_MENU,
            data,
            state,
            subtitle=lambda: (
                f"Logged in as {user} | Lab is "
                f"{'OPEN' if state['lab_open'] else 'CLOSED'}"
            ),
        )
    # no need except here since if there are an error it would just go to the next iteration inside the  run_menu
    finally:
        log_event("LOGOUT", user=user)
        state["user"] = None
    show("LOgged out")


def open_lab(_data, state):
    set_lab(state, True)


def close_lab(_date, state):
    set_lab(state, False)


def search_inventory(data, _state):
    items = data["items"]
    kind = ask_choice(
        "Search by: ",
        {
            "1": "Text in the name, tag or category",
            "2": "Status",
            "3": "Condition below a percentage",
        },
    )

    if kind == "1":
        text = ask_text("Search text: ").lower()
        matches = {
            tag: rec
            for tag, rec in items.items()
            if text in tag.lower()
            or text in rec["item"].lower()
            or text in rec["category"].lower()
        }  # error came from here, should be matches not match
    elif kind == "2":
        statuses = {str(n): s for n, s in enumerate(ITEM_STATUSES, 1)}
        choose = statuses[
            ask_choice("Status: ", statuses)
        ]  # remember the inner loop will become the choice and what's returned here would be the key then the outer
        # statuses determines what value base from the key ask_choice return
        matches = {tag: rec for tag, rec in items.items() if rec["status"] == choose}
    else:
        limit = ask_number("show equipment below(%)", maximum=100)
        matches = {tag: rec for tag, rec in items.items() if rec["condition"] < limit}
    show_inventory(matches)


def add_equipment(data, state):
    items = data["items"]
    while (
        True
    ):  # this parts function is to input the item and search if the that pattern already exist. If the uid pattern already exist then retry
        tag = ask_text(
            "Ask tag(example MOU-006): ",
            ASSET_TAG_PATTERN,
            upper=True,
            error="Use 2-4 letters, a hypen and 3 digits, like the example given earlier",
        )
        if tag not in items:
            break
        show(f"{tag} already exist. Use a different tag")
    name = ask_text(
        "Equipment name: ",
        ITEM_NAME_PATTERN,
        error="Use 2-40 letters, digits and special characters like / ( ) . +- ",
    )
    category = CATEGORY_CHOICES[
        ask_choice("CATEGORY: ", CATEGORY_CHOICES)
    ]  # the inner CATEGORY_CHOICE serves as the validator inside the ask_text. if correct then ask_text will return either one of the item insdie the CATEGORY_CHOICE
    # the CATEGORY_CHOICE here selects the item based on what ever ask_text return.
    # do not use ask_text here because ask_text will expect a str not dicts.  I used ask_text in the earlier testing and it returned an error when it reached this point
    # it returned an error because ask_text is designed for single value and its parameter expects(prompt, pattern,etc...) while in here i did (prompt, option) which cause the error
    try:
        name = check_name_category(
            items, name, category
        )  # check if there are any names similar or the same in the list
    except ValueError as error:
        show(f" {error}", "red")
        return
    condition = ask_condition("Condition (0-100%): ")
    status = AVAILABLE if condition >= REPAIR_BELOW else MAINTENANCE
    items[tag] = {
        "asset_tag": tag,
        "item": name,
        "category": category,
        "condition": condition,
        "status": status,
    }
    persist(data)  # this saves the data
    log_event("ADD", tag=tag, item=name, condition=condition, by=state["user"])
    show(f"Added {name} ({tag}) with status ({status}).", "green")


def pick_editable_item(items, action):
    tag = ask_text(
        "Asset tag(Enter to cancel): ",
        ASSET_TAG_PATTERN,
        upper=True,
        allow_blank=True,
        error="Tag look like MOU-006",
    )  # we allow blanks her so that if the user -
    # doesn't know what to enter, the function will exst and goes to one of the error or misinput handling here

    if not tag:
        return None, None
    item = items.get(
        tag
    )  # this is the part that get the specific item row in the iterable dict
    if item is None:
        show(f"{tag} does not exist.", "red")
        return None, None
    if item["status"] in [BORROWED, PENDING]:
        show(f" {tag} is {item["status"]},, so it cannot be {action} now.", "red")
        return None, None
    return tag, item


def update_equipment(data, state):
    tag, item = pick_editable_item(
        data["items"], "update"
    )  # this part is responsible for having a specific row and column of data

    if tag is None:
        return
    field = ask_choice(
        "Field to change: ", {"1": "Name", "2": "Category", "3": "Condition %"}
    )

    try:
        if field == "1":
            column, old = "item", item["item"]
            new = check_name_category(
                data["items"],
                ask_text(
                    "New name: ",
                    ITEM_NAME_PATTERN,
                    error="Use 2-40 letters, digits, and special characters like / ( ) . + -",
                ),
                item["category"],
                tag,
            )
            # we want to make our tag here as the ignoring_tag to avoid confusion in the logic in chec_name_categroy.
            # if we left tag nto become the ignore_tag then there's a chance that the tag we're currently editing(which is also stored inside items dict) could get placed inside a set of items that can be edited
        elif field == "2":
            column, old = "category", item["category"]
            new = CATEGORY_CHOICES[ask_choice("New category: ", CATEGORY_CHOICES)]
            check_name_category(data["items"], item["item"], new, tag)
        else:
            column, old = "condition", item["condition"]
            new = ask_condition("New condition (0-100%): ")
    except (
        ValueError
    ) as error:  # this will only be triggered if check_nam_category or ask_condition raised an error
        show(f"{error}", "red")
        return
    if new == old:
        show(f"Nothing changed: the new value equals the old one.", "yellow")
        return
    item[column] = new
    persist(data)
    log_event("UPDATE", tag=tag, field=column, old=old, new=new, by=state["user"])
    show(f"{tag}: {column} changed from {old} to {new}.", "green")
    low = column == "condition" and new < REPAIR_BELOW
    if (
        low and item["status"] == AVAILABLE
    ):  # NOW KEEP IN MIND THAT THIS WILL ONLY BE TRIGGERED IF THE STATUS OF THE ITEM IS AVAILABLE, WHICH WILL ONLY HAPPEN IF WE MANUALLY CHANGE THE CONDITION AND STATUS.
        show(
            f"the condition is below {REPAIR_BELOW}%. Consider changing the status to MAINTENANCE."
        )


def change_status(data, state):
    tag, item = pick_editable_item(data["items"], "changed")

    if tag is None:
        return

    options = {str(n): s for n, s in enumerate(STAFF_SETTABLE, 1)}
    new = options[ask_choice(f"New status for {tag}: ", options)]

    if new == item["status"]:
        show(f"{tag} is already {item["status"]}")
        return
    old, item["status"] = item["status"], new
    persist(data)

    log_event("STATUS", tag=tag, old=old, new=new, by=state["user"])
    show(f"{tag} is now {new}.", "green")


def remove_equipment(data, state):
    tag, item = pick_editable_item(data["items"], "removed")

    if tag is None:
        return

    if not ask_yes_no(f"Delete {tag} ({item["item"]})?"):
        show("Cancelled. No item was deleted")
        return
    del data["items"][tag]
    persist(data)
    log_event("DELETE", tag=tag, item=item["item"], by=state["user"])
    show(f"{tag} was removed from the library.", "green")


def view_borrowings(data, _state):
    choice = ask_choice(
        "Show: ",
        {
            "1": "Currently out (borrowed or awaiting evaluation)",
            "2": "Completed returns",
            "3": "All records",
        },
    )
    wanted = {
        "1": (BORROWED, PENDING),
        "2": (RETURNED,),
        "3": (BORROWED, PENDING, RETURNED),
    }[choice]
    show_borrowings(
        {uid: rec for uid, rec in data["borrowings"].items() if rec["status"] in wanted}
    )


def evaluate_pending(data, state):
    pending = {
        uid: rec for uid, rec in data["borrowings"].items() if rec["status"] == PENDING
    }  # this generator creates a dictionary for pending
    if not pending:
        show("No returns are waiting for evaluation")
        return
    show_borrowings(pending)  # show or display the pending library
    uid = ask_text("\n UID to evalute(Enter to cancel): ", allow_blank=True, upper=True)
    if not uid:
        return
    record = pending.get(uid)
    if record is None:
        show(
            f"{uid} uid either does not exist or is not waiting for evaluation.", "red"
        )
        return
    percent = ask_condition(
        f"condition of {record["item"]} ({record["asset_tag"]}) after inspection (0-100%): "
    )
    status = finish_return(data, record, percent)
    persist(data)
    log_event(
        "EVALUATE",
        uid=uid,
        tag=record["asset_tag"],
        condition=percent,
        status=status,
        by=state["user"],
    )
    show(
        f"Evaluated: {condition_label(percent)} ({percent}%). "
        f"The equipment is now {status}.",
        "green",
    )


def show_report(data, _state):
    items = list(data["items"].values())
    loans = list(data["borrowings"].values())
    if not items:
        show("There is no equipment to report on.", "yellow")
        return
    conditions = [rec["condition"] for rec in items]
    weakest = min(items, key=lambda x: x["condition"])
    repair = [rec["asset_tag"] for rec in items if rec["condition"] < REPAIR_BELOW]
    times = count_by(loans, "item")
    show("EQUIPMENT REPORT", "bold")
    report_line("Equipment units", len(items))
    report_line("Average condition", f"{average(*conditions):.1f}%")
    report_line(
        "Lowest Condition",
        f"{weakest["asset_tag"]} {weakest["item"]} {weakest["condition"]}",
    )
    report_line(f"Below {REPAIR_BELOW}% condition", ",".join(repair) or "None")
    report_line(f"loans on record", len(loans))
    if times:
        top = max(times, key=times.get)
        report_line("Most borrowed", f"{top} ({times[top]} times)")
    else:
        report_line("Most borrowed", "no loans yet")
    show("\n Units per status:")
    for status, count in sorted(count_by(items, "status").items()):
        report_line(f" {status}", f"{count}")
    show("\n Units per category:")
    for category, count in sorted(count_by(items, "category").items()):
        report_line(f" {category}", f"{count}")


def view_missing(data, _state):
    entries = sorted(
        data["missing"].values(), key=lambda rec: rec["times_requested"], reverse=True
    )
    if not entries:
        show("Nobody has asked for missing equipment yet.")
        return
    header = f"{'#':<4}{'Requested item':<30}{'Times':>6}  {'Last asked':<20}"
    show(header, "bold")
    show("-" * len(header))
    for number, entry in enumerate(entries, start=1):
        show(
            f"{number:<4}{entry['item_name']:<30.29}"
            f"{entry['times_requested']:>6}  {entry['last_requested']:<20}"
        )


def view_log(
    _data, _state
):  # _data,_state won't be used here, I only put it there since action from run_menu will put (data)
    lines = read_log()
    if not lines:  # will be triggered if there are no logs inside
        show("The activity log is empthy. The log document must be missing", "red")
        return
    show(
        f"Last {min(len(lines), RECENT_LOG_LINES)} of {len(lines)} log lines", "green"
    )

    for line in lines[-RECENT_LOG_LINES:]:
        show(line)


def add_staff_account(data, state):
    create_account(data, state["user"])


# MENU AREA------------------------------------------------------------------------------------------------------------------------------------------------
def run_menu(title, menu, data, state, subtitle=None, big=False, aliases=None):
    """
    THIS IS BASICALLY THE FRONT END OF THE APPLICATION. THIS IS WHAT LOOPS UNTIL THE APPLICATION GETS SAVE AND EXIT OR WHEN A KEYBOARDINTERUPTION IS DETECTED
    """

    notice = ""
    while True:
        clear_screen()
        banner(title)
        if subtitle is not None:
            show(subtitle(), "bold")
        show("")
        for key, (label, _action) in menu.items():
            show(f"{'['+ key +']':<6}{label}")
        if notice:
            show(f"\n{notice}", "red")
        choice = input("\nChoice: ").strip().lower()
        choice = (aliases or {}).get(
            choice, choice
        )  # this sorth of get what we input and try to match it from the aliases then it returns the value of the matched key
        """for this one even if the input is the key or value, it will return something true, else it returns whatever we input there"""
        if choice not in menu:
            notice = f"['{choice}' is not a valid choice]"
            continue
        notice = ""
        label, action = menu[choice]
        if action is None:
            return  # this will get activated when the user pick 0
        clear_screen()
        if big:
            banner(label)
        else:
            show(f"==={label.upper()}===", "bold cyan")
        # action(data, state)  # this is the part that activate the functoin in the option MAIN_MENU
        action(data, state)
        pause()  # after this it would go to the next iteration


# options -----------------------------------------------------------------
MAIN_MENU = {
    "1": ("Borrow equipment", borrow_equipment),
    "2": ("Return equipment", return_equipment),
    "3": ("Staff", staff_console),
    "0": ("Save and exit", None),
}
MENU_ALIASES = {"borrow": "1", "return": "2", "staff": "3", "exit": "0"}

STAFF_MENU = {
    "1": ("Open the lab", open_lab),
    "2": ("Close the lab", close_lab),
    "3": ("View inventory", view_inventory),
    "4": ("Search inventory", search_inventory),
    "5": ("Add equipment", add_equipment),
    "6": ("Update equipment details", update_equipment),
    "7": ("Change equipment status", change_status),
    "8": ("Remove equipment", remove_equipment),
    "9": ("View borrowings", view_borrowings),
    "10": ("Evaluate pending returns", evaluate_pending),
    "11": ("Equipment report", show_report),
    "12": ("Requested but missing equipment", view_missing),
    "13": ("View activity log", view_log),
    "14": ("Add a staff account", add_staff_account),
    "0": ("Log out", None),
}


def main():
    """data, notes = load_all()
    show_inventory(data["items"])"""
    data, notes = (
        load_all()
    )  # this parts return all of the items inside the csv, and it would then be stored inside the data dictionary
    """WHAT WOULD HAPPEN HERE IS DATA WOULD BE A DICTIONARY BUT INSIDE OF THAT THERE WOULD BE ANOTHER DICTINARY WHICH CONTENTS ARE THE CSV DATA"""
    # state = {"lab_open": False, "user": None}  # default value in the menu
    state = {"lab_open": False, "user": None}
    # tempoary for the test of add_equipment
    log_event(
        "START", items=len(data["items"]), loans=len(data["borrowings"])
    )  # this will automatically run when we start the program

    try:
        for text, style in notes:
            show(text, style)
        if notes:
            pause()
        if not data[
            "accounts"
        ]:  # this will run if there are no staff accounts regestered at the account.csv
            first_run_setup(data)
        run_menu(
            "LAB BORROWING",
            MAIN_MENU,
            data,
            state,
            big=True,
            aliases=MENU_ALIASES,
            subtitle=lambda: "Equipment lending is "
            f"{"OPEN" if state["lab_open"] else "CLOSED"}",
        )
    except (KeyboardInterrupt, EOFError):
        show("\n Program Interrupted.", "yellow")
    finally:  # this will always run  no matter if there's an error or not
        error = save_all(data)
        for message in error:
            show(message, "bold red")
        if not error:  # there are no errors found
            show(
                f"Saved {len(data['items'])} item(s) and {len(data['borrowings'])} loan(s). Goodbye",
                "green",
            )


if __name__ == "__main__":
    main()
