# DESIGN_DOCUMENT

Created: December 7, 2026 10:46 AM

# PROBLEM STATEMENT

### 1.1 The problem

A computer laboratory lends out equipment: peripherals (mouse, keyboard, monitor), internal components (CPU fans, motherboards, cables, CPUs, GPUs) and complete computer units. Without a written record it is hard to say **who has which item, whether it came back, and in what condition**. Damaged items go unnoticed and are lent out again, borrowers who cannot get an item leave without leaving any trace of what they wanted, and staff cannot see which equipment is used most.

This program is a console application that replaces the informal record. It keeps an inventory, lends and takes back equipment, records the condition of each returned item, and gives the laboratory staff reports. Data is kept in CSV files and survives closing the program.

### 1.2 The users

| User | Who | What they do | Login |
| --- | --- | --- | --- |
| **Borrower** | A student, an instructor or organization member, or an administrator/staff member of the college | Borrows equipment and returns it | None. Identified by the name and ID number typed at each loan |
| **Laboratory staff** (administrator) | The person who runs the laboratory | Opens and closes the lending period, manages the inventory, decides the condition of returns nobody could rate, reads reports and the activity log | **Yes**: username and password |

### 1.4 Inputs

| Who | Input | Form | When |
| --- | --- | --- | --- |
| Anyone | Menu choice | a number (`1`) or a word (`borrow`, `return`, `staff`, `exit`) | every menu |
| Borrower | Equipment wanted | name (`mouse`) or asset tag (`MOU-001`), any case | BORROW (3 tries) |
| Borrower | Borrower type | `1` ADMIN/STAFF, `2` INSTRUCTOR/ORG, `3` STUDENT | BORROW |
| Borrower | Full name and ID number | letters; letters, digits and hyphens | BORROW |
| Borrower | UID | `LAB-` and 6 characters | RETURN (3 tries) |
| Borrower | Equipment being returned | name or asset tag | RETURN (3 tries) |
| Borrower | Condition of the equipment | a whole number 0 to 100, `%` optional | RETURN (3 tries) |
| Staff | Username and password | text; the password is hidden | STAFF (3 tries) |
| Staff | Asset tag, equipment name, category, condition, status | see the field tables in section 2 | add, update, change status, remove |
| Staff | Search text, status, or a percentage | text or number | search inventory |
| Staff | Yes or no | `y` / `n` | confirming a deletion |
| Staff | UID and an inspected condition | `LAB-...`, RANDOMIZE | evaluate pending returns |
| Program | The data files | `records.csv`, `borrowings.csv`, `staff_accounts.csv`, `missing_requests.csv` |  |

### 1.5 Outputs

| Output | Shown to | Content |
| --- | --- | --- |
| Available-equipment table | Borrower | each kind of equipment that can be lent now, with its category and how many are free |
| Receipt | Borrower | the **UID**, the equipment and its tag, the borrower and the date |
| Return result | Borrower | the condition word (EXCELLENT, GOOD, FAIR, POOR), or a notice that staff will assess it |
| Error messages | Anyone | what was wrong and how many attempts are left |
| Inventory and loan tables | Staff | aligned tables with row numbers, filterable by text, status or condition |
| Equipment report | Staff | units, average and lowest condition, units below 50%, loans on record, most-borrowed equipment, units per status and per category |
| Missing-equipment list | Staff | what people asked for that is not stocked, most requested first |
| Activity log view | Staff | the last 30 lines of the log |
| Saved files | The next run | the four CSV files, plus the text file `activity_log.txt` |

### 1.6 Rules

**The lending period**

1. The laboratory is **closed every time the program starts**. Only staff can open it, and only staff can close it again.
2. While it is closed, BORROW and RETURN are refused with a message. The STAFF command stays available so staff can open it.

**Borrowing**

1. Only a unit whose status is `AVAILABLE` can be lent. Units that are borrowed, in maintenance, or waiting for evaluation cannot.
2. Equipment is requested by name or asset tag, ignoring case. The borrower has **3 attempts**; after the third failure the name is recorded as a missing-equipment request.
3. Each borrower type may only borrow the categories listed for it. At present every type may borrow every category; the rule is kept in one place so it can be tightened.
4. A person (identified by ID number) cannot hold two open loans of the same equipment name at once.
5. Every loan gets a unique, random UID. The UID is needed to return the item.

**Returning**

1. The borrower must give a valid UID (3 attempts) and name the equipment borrowed under it (3 attempts).
2. A returned item with a condition **below 50** goes to `MAINTENANCE`; 50 or more goes back to `AVAILABLE`.
3. If the condition cannot be entered in 3 attempts, the program does **not** assume damage. The loan and the item become `PENDING_EVALUATION` and a staff member decides.

**Inventory and staff**

1. Staff must log in (3 attempts). The first account is created the first time the program runs.
2. A new password needs at least 8 characters and must be typed twice. Passwords are stored only as a salted hash.
3. Equipment that is `BORROWED` or `PENDING_EVALUATION` cannot be updated, have its status changed, or be deleted.
4. Units that share a name must share a category.
5. Asset tags must be unique. A deletion needs confirmation, and a tag that does not exist is reported.

**Data**

1. Data is loaded at start and saved after every change and again on exit.
2. A missing data file starts empty. A damaged file is copied to a `.bak` file before the program starts with an empty table, so nothing is lost.
3. Every important action is appended to the activity log with a time stamp. The log is never overwritten.

### 1.8 Sample runs (simulated)

#### 1.8.1 A normal run: a student borrows a mouse

The laboratory is open. The student chooses BORROW and sees what is free, then types `mouse`, picks borrower type `3` (STUDENT), and gives a name and ID number.

```
Available equipment right now:
#   Equipment             Category          Free
------------------------------------------------
1   CPU                   COMPONENT            2
2   CPU fan               COMPONENT            3
3   Desktop computer      COMPUTER_UNIT        3
4   GPU                   COMPONENT            2
5   High-end computer     COMPUTER_UNIT        2
6   I/O cable             COMPONENT            5
7   Keyboard              PERIPHERAL           4
8   Monitor               PERIPHERAL           4
9   Motherboard           COMPONENT            2
10  Mouse                 PERIPHERAL           5

Equipment to borrow: mouse

Found: Mouse (PERIPHERAL)
[1] ADMIN/STAFF
[2] INSTRUCTOR/ORG
[3] STUDENT
Who is borrowing: 3
Full name: Juan Dela Cruz
ID number: 2021-00123
+--------------------------------------------+
| BORROWED                                   |
| UID       : LAB-ZDM6ZD                     |
| Equipment : Mouse (MOU-001)                |
| Borrower  : Juan Dela Cruz                 |
| Date      : 2026-12-07 02:03:45            |
+--------------------------------------------+
Keep your UID. You need it to return the equipment.
```

#### 1.8.2 Inputs that produce an error

Each block below is a real run with the typed input shown after each prompt.

**Error 1: the laboratory is closed.** The program has just started, so staff have not opened the lab. The borrower chooses BORROW.

```
The laboratory is currently closed. Please see the staff.
```

*Result:* nothing is asked and nothing changes. The borrower is returned to the menu.

**Error 2: borrowing something already held.** The same student tries to borrow a second mouse while the first loan is open.

```
Equipment to borrow: mouse

Found: Mouse (PERIPHERAL)
[1] ADMIN/STAFF
[2] INSTRUCTOR/ORG
[3] STUDENT
Who is borrowing: 3
Full name: Juan Dela Cruz
ID number: 2021-00123
You are already borrowing Mouse (UID LAB-ZDM6ZD). Return the item your borrowed first.
```

*Result:* refused, and the message names the UID that must be returned first.

**Error 3: a typing mistake in the equipment name, then invalid formats.** The borrower misspells `keyboard`, then types a name containing a digit and an ID number that is too short.

```
[the available-equipment table is shown first, as in 1.8.1]

Equipment to borrow: keyboad
 'keyboad' is not in the inventory. Did you mean 'Keyboard'? (2) attempt(s) left
Equipment to borrow: keyboard

Found: Keyboard (PERIPHERAL)
[1] ADMIN/STAFF
[2] INSTRUCTOR/ORG
[3] STUDENT
Who is borrowing: 3
Full name: J0hn
 Use letters, spaces, and special characters like . ' -. You must follow the pattern
Full name: Maria Santos
ID number: 12
 Use 4-20 letters, digits or hyphens. You must follow the pattern
ID number: 2021-00456
+--------------------------------------------+
| BORROWED                                   |
| UID       : LAB-P8R2CP                     |
| Equipment : Keyboard (KEY-001)             |
| Borrower  : Maria Santos                   |
| Date      : 2026-12-07 02:03:45            |
+--------------------------------------------+
Keep your UID. You need it to return the equipment.
```

*Result:* the program suggests the right name, explains each rejected field, and asks again. Nothing is saved until every field is valid.

**Error 4: equipment the laboratory does not have.** The borrower asks for `rtx 4090` three times.

```
[the available-equipment table is shown first, as in 1.8.1]

Equipment to borrow: rtx 4090
 'rtx 4090' is not in the inventory.  (2) attempt(s) left
Equipment to borrow: RTX  4090
 'RTX 4090' is not in the inventory.  (1) attempt(s) left
Equipment to borrow: rtx 4090
 'rtx 4090' is not in the inventory. ...
Too many unknown names. Ask the staff what is available or look at the list.
```

*Result:* after the third failure the request is recorded, and staff can see it:

```
#   Requested item                 Times  Last asked
--------------------------------------------------------------
1   rtx 4090                           1  2026-12-07 02:03:45
```

**Error 5: the condition cannot be entered.** The student returns the mouse but types `abc`, `150` and `-5` for its condition.

```
Enter your UID: lab-zdm6zd

Borrowed: Mouse (MOU-001)
Which equipment are you returning? Mouse
Condition of the equipment abc
 Enter the condition as a number from 0 to 100, for example 85. (2) attempt(s) left
Condition of the equipment 150
 150 should be from 0 to 100 (1) attempt(s) left
Condition of the equipment -5
 -5 should be from 0 to 100...
The condition could not be entered. The equipment is marked PENDING EVALUATION and a staff member will assess it.
```

*Result:* the program does not guess that the mouse is damaged. The loan is held for staff, and it appears in the staff view of items still out:

```
[1] Currently out (borrowed or awaiting evaluation)
[2] Completed returns
[3] All records
Show: 1
#   UID         Tag      Equipment         Borrower            Borrowed          Cond.  Status
------------------------------------------------------------------------------------------------------------
1   LAB-ZDM6ZD  MOU-001  Mouse             Juan Dela Cruz      2026-12-07 02:03      -  PENDING_EVALUATION
2   LAB-P8R2CP  KEY-001  Keyboard          Maria Santos        2026-12-07 02:03      -  BORROWED

2 record(s)
```

# Data design

### 2.1 What is stored

The program keeps **four collections of records** and one **text log**.

| Collection | One record is... | Unique ID | CSV file | Key in the `data` dictionary |
| --- | --- | --- | --- | --- |
| Equipment | one physical unit | `asset_tag` | `data/records.csv` | `data["items"]` |
| Loans | one borrowing | `uid` | `data/borrowings.csv` | `data["borrowings"]` |
| Staff accounts | one staff login | `username` | `data/staff_accounts.csv` | `data["accounts"]` |
| Missing requests | one kind of equipment nobody could get | `item_name` | `data/missing_requests.csv` | `data["missing"]` |
| Activity log | one action, as a line of text | (time stamp) | `data/activity_log.txt` | (not loaded; only appended) |

Borrowers have no table of their own. They are described by the name and ID number copied onto each loan.

### 2.2 Which structures hold the data, and why

| Structure | Used for | Why this one |
| --- | --- | --- |
| **Dictionary of dictionaries** | each table: `data["items"]["MOU-001"]` is the record of one unit | The **outer key is the unique ID**, so finding a record is one lookup, a duplicate ID is caught with `tag in items`, and deleting or updating needs no searching. The **inner dictionary** gives every column a name (`record["condition"]`), which is clearer and safer than remembering that the condition is "item number 3" |
| **Dictionary** | `data` (the four tables), `state` (is the lab open, who is logged in), the two menus, `BORROWER_GROUPS`, `CATEGORY_CHOICES`, `STATUS_STYLES` | Each maps a key to a meaning: a typed number to a function, a status to a colour |
| **List** | the matching asset tags from a search, the loans sorted by date, the lines of the log, the error messages from saving | Order matters, items repeat, and the contents change in size |
| **Tuple** | `CATEGORIES`, `ITEM_STATUSES`, `STAFF_SETTABLE`, `CONDITION_LABELS`, and the entries of `TABLES` | These are fixed facts that must never change while the program runs. A tuple also carries two values back from a function, such as `(value, last_text)` |
| **Set** | the categories each borrower type may borrow (`GROUP_ACCESS`) | Only "is this category allowed?" matters. There is no order and no duplicates |

**Why not a list of dictionaries?** Finding a unit would mean looping through every record, and the duplicate check, update and delete would all need that loop. **Why not a list of tuples?** Fields would be reached by position, and a tuple cannot be changed, so every status change would mean rebuilding the record.

### 2.3 Fields

#### Equipment: `data/records.csv`

| Field | Type in memory | Type in the CSV | Meaning | Example |
| --- | --- | --- | --- | --- |
| `asset_tag` | str | str | **Unique ID.** Label on the physical unit: 2-4 letters, a hyphen, 3 digits. | `MOU-001` |
| `item` | str | str | Name of the equipment type; units of one type share the name. | `Mouse` |
| `category` | str | str | One of `PERIPHERAL`, `COMPONENT`, `COMPUTER_UNIT`. | `PERIPHERAL` |
| `condition` | **int** | text of a whole number | **Numeric field.** Health of the unit, 0 to 100 (percent). | `95` |
| `status` | str | str | One of `AVAILABLE`, `BORROWED`, `MAINTENANCE`, `PENDING_EVALUATION`. | `AVAILABLE` |

#### Loans: `data/borrowings.csv`

| Field | Type in memory | Type in the CSV | Meaning | Example |
| --- | --- | --- | --- | --- |
| `uid` | str | str | **Unique ID** of the loan, made when the item is lent: `LAB-` and 6 random characters. | `LAB-7K3M9Q` |
| `asset_tag` | str | str | Which unit was lent (links to `items`). | `MOU-001` |
| `item` | str | str | Copy of the equipment name, so the history still reads correctly if the unit is later deleted. | `Mouse` |
| `borrower_id` | str | str | The borrower's student or employee number, in capitals. | `2021-00123` |
| `borrower_name` | str | str | The borrower's full name. | `Juan Dela Cruz` |
| `group` | str | str | `ADMIN/STAFF`, `INSTRUCTOR/ORG` or `STUDENT`. | `STUDENT` |
| `borrowed_at` | str | str | Date and time the loan was made, `YYYY-MM-DD HH:MM:SS`. | `2026-12-06 18:07:09` |
| `returned_at` | str | str | Date and time of the return; empty until returned. | `2026-12-06 18:20:41` or empty |
| `return_condition` | str | str | Condition (0-100) given at the return; empty until a condition is known. Kept as text because it can be empty. | `85` or empty |
| `status` | str | str | `BORROWED`, `PENDING_EVALUATION` or `RETURNED`. | `BORROWED` |

#### Staff accounts: `data/staff_accounts.csv`

| Field | Type in memory | Type in the CSV | Meaning | Example |
| --- | --- | --- | --- | --- |
| `username` | str | str | **Unique ID.** Staff login name, stored in lowercase. | `admin` |
| `salt` | str | str | 32 hex characters of random data, different for every account. | `9f2c...` |
| `password_hash` | str | str | 64 hex characters: PBKDF2-HMAC-SHA256 of the password and salt. The password itself is never stored. | `a41e...` |
|  |  |  |  |  |

#### Missing requests: `data/missing_requests.csv`

| Field | Type in memory | Type in the CSV | Meaning | Example |
| --- | --- | --- | --- | --- |
| `item_name` | str | str | **Unique ID.** What was asked for, in lowercase. | `rtx 4090` |
| `times_requested` | **int** | text of a whole number | **Numeric field.** How many times it was asked for. | `3` |
| `last_requested` | str | str | Date and time of the latest request. | `2026-12-06 18:07:09` |

A CSV file holds only text. When a file is loaded, the columns that must be numbers (`condition`, `times_requested`) are converted with `int()` once, so the rest of the program can compare and average them.

### 2.4 How the records relate

| Link | Meaning |
| --- | --- |
| `borrowings.asset_tag` -> `items.asset_tag` | which unit a loan is for. A loan sets the unit's status to `BORROWED`; a return sets it to `AVAILABLE` or `MAINTENANCE` |
| `borrowings.item` = `items.item` | the same equipment name. It is copied onto the loan so history survives a deleted unit, and it is how "one open loan per person per equipment" is checked |
| `borrowings.borrower_id` | identifies the person across loans; there is no separate people table |
| `missing.item_name` | a name that matched **no** unit, so it has no asset tag to point to |
| `accounts.username` | appears in the activity log (`by=` / `user=`) to say who did something |

### 2.5 How the unique IDs are made

| ID | Format | How it is made | Why |
| --- | --- | --- | --- |
| `asset_tag` | `MOU-006`: 2-4 capital letters, a hyphen, 3 digits | typed by staff when adding equipment | short enough to read off a label and type |
| `uid` | `LAB-7K3M9Q`: `LAB-` and 6 characters | chosen at random from `ABCDEFGHJKMNPQRSTUVWXYZ23456789`, repeated until it is not already used | the borrower must type it, so the alphabet leaves out look-alike characters (`0/O`, `1/I/L`); random, so nobody can guess another person's UID |
| `username` | 3-20 letters, digits or `_` | typed by staff, saved in lowercase |  |
| `item_name` (missing) | the requested name in lowercase | taken from what was typed | `RTX 4090` and `rtx 4090` count as the same request |

### 2.6 How the status values change

**Equipment (`items.status`)**

| From | To | Caused by |
| --- | --- | --- |
| (new) | `AVAILABLE`, or `MAINTENANCE` if its condition is under 50 | staff add equipment |
| `AVAILABLE` | `BORROWED` | a borrower is given the unit |
| `BORROWED` | `AVAILABLE` (condition 50 or more) or `MAINTENANCE` (under 50) | the item is returned with a valid condition |
| `BORROWED` | `PENDING_EVALUATION` | 3 failed attempts to give the condition |
| `PENDING_EVALUATION` | `AVAILABLE` or `MAINTENANCE` | staff enter the inspected condition |
| `AVAILABLE` and `MAINTENANCE` | each other | staff change the status by hand |
| any | (deleted) | staff delete it; refused while `BORROWED` or `PENDING_EVALUATION` |

**Loan (`borrowings.status`)**

```
 BORROWED ---- valid condition ------------------------------> RETURNED
     |                                                            ^
     +---- 3 invalid conditions --> PENDING_EVALUATION ---- staff evaluate
```

### 2.7 Sample records

**In memory** (one record of `data["items"]`, with `condition` already a number):

python

```python
data["items"]["MOU-001"] = {    "asset_tag": "MOU-001", "item": "Mouse", "category": "PERIPHERAL",    "condition": 100, "status": "AVAILABLE",}
```

**In the files** (real rows produced by the runs in section 1.8):

`data/records.csv` (the first rows of the seed data)

```
asset_tag,item,category,condition,status
MOU-001,Mouse,PERIPHERAL,100,AVAILABLE
MOU-002,Mouse,PERIPHERAL,95,AVAILABLE
MOU-003,Mouse,PERIPHERAL,90,AVAILABLE
```

`data/borrowings.csv`

```
uid,asset_tag,item,borrower_id,borrower_name,group,borrowed_at,returned_at,return_condition,status
LAB-ZDM6ZD,MOU-001,Mouse,2021-00123,Juan Dela Cruz,STUDENT,2026-12-07 02:03:45,2026-12-07 02:03:45,,PENDING_EVALUATION
LAB-P8R2CP,KEY-001,Keyboard,2021-00456,Maria Santos,STUDENT,2026-12-07 02:03:45,,,BORROWED
```

`data/missing_requests.csv`

```
item_name,times_requested,last_requested
rtx 4090,1,2026-12-07 02:03:45
```

`data/staff_accounts.csv` (the password was `Passw0rd!`; only the salt and the hash are stored)

```
username,salt,password_hash
admin,83c3bbfac085efddbb1d2d5d8756fb09,0e41070db997cb6aec33d16c6f803bfa73f52cb850074ba01eee4c39f371a5d2
```

`data/activity_log.txt` (one line per action, appended)

```
2026-12-07 02:03:45 | ACCOUNT_CREATE user=admin by=SETUP
2026-12-07 02:03:45 | BORROW uid=LAB-ZDM6ZD tag=MOU-001 borrower=2021-00123 group=STUDENT
2026-12-07 02:03:45 | BORROW uid=LAB-P8R2CP tag=KEY-001 borrower=2021-00456 group=STUDENT
2026-12-07 02:03:45 | MISSING_ITEM name=rtx_4090
2026-12-07 02:03:45 | RETURN_PENDING uid=LAB-ZDM6ZD tag=MOU-001
```

### 2.8 Files and how they are kept safe

| Moment | What happens |
| --- | --- |
| **Start** | all four CSV files are read into `data`. A missing file gives an empty table; a damaged file is copied to `<name>.<time>.bak` first, then an empty table is used and a red note is shown |
| **After every change** | all four tables are written again, so a crash loses at most the action in progress |
| **Saving** | each file is written to a temporary file first and then swapped in, so a failed save never destroys the existing file |
| **Exit or Ctrl+C** | the program saves one last time and logs `EXIT` |
| **Log** | opened in append mode only. Lines look like `2026-12-07 02:03:45 | BORROW uid=LAB-ZDM6ZD tag=MOU-001 borrower=2021-00123 group=STUDENT` |

Passwords are never written as typed. Each account stores a random salt and the PBKDF2-HMAC-SHA256 hash (200,000 rounds) of the password with that salt. To check a login the program hashes the typed password with the stored salt and compares the two hashes.

### 2.9 Seed data

`data/records.csv` ships with **34 fictional equipment records** of **10 kinds**. Two units start in `MAINTENANCE` (condition under 50) so that the report and the status filters have something to show.

| Equipment | Category | Units |
| --- | --- | --- |
| Mouse | PERIPHERAL | 5 |
| Keyboard | PERIPHERAL | 5 |
| Monitor | PERIPHERAL | 4 |
| CPU fan | COMPONENT | 3 |
| Motherboard | COMPONENT | 2 |
| I/O cable | COMPONENT | 6 |
| CPU | COMPONENT | 2 |
| GPU | COMPONENT | 2 |
| Desktop computer | COMPUTER_UNIT | 3 |
| High-end computer | COMPUTER_UNIT | 2 |

### 2.10 Rules the data must obey

- Every `asset_tag`, `uid`, `username` and `item_name` is **unique** in its table. A file that repeats or blanks one is treated as damaged.
- `condition` is a whole number from 0 to 100.
- `status`, `category` and `group` only ever hold the values listed in the field tables.
- A unit's `status` is `BORROWED` exactly when an open loan points to it; `PENDING_EVALUATION` exactly when a loan waiting for staff points to it.
- Units that share an equipment name share a category.

## PSEUDOCODE

Complete pseudocode for the Lab Equipment Borrowing System (`display.py`, `file_io.py`, and `main.py`).

---

**1. `display.py` — Console Output & Formatting**

```
text
MODULE display:
    TRY importing Rich (Console, Panel, Text)
        _console = new Console()
    CATCH ImportError
        _console = NULL
    TRY importing pyfiglet
    CATCH ImportError
        pyfiglet = NULL
    FUNCTION clear_screen():
        IF _console IS NOT NULL THEN
            _console.clear()
        ELSE
            PRINT 3 blank lines
    FUNCTION show(message = "", style = ""):
        IF _console IS NOT NULL THEN
            _console.print(message, style=style, markup=False, highlight=False, soft_wrap=True)
        ELSE
            PRINT message
    FUNCTION banner(title):
        IF pyfiglet IS NOT NULL THEN
            TRY
                art = pyfiglet.figlet_format(title, font="small", width=100)
            CATCH FontNotFound
                art = ""
            IF trimmed(art) IS NOT EMPTY THEN
                CALL show(rstrip(art), "bold cyan")
                RETURN
        CALL show("===" + title + "===", "bold cyan")
    FUNCTION panel(text, title = "", style = ""):
        IF _console IS NOT NULL THEN
            _console.print(Panel(Text(text), title=title, border_style=style OR "none"))
        ELSE
            IF title IS NOT EMPTY THEN CALL show("--- " + title + " ---")
            ELSE CALL show(40 hyphens)
            CALL show(text)
            CALL show(40 hyphens)
```

---

**2. `file_io.py` — CSV Persistence & Activity Logging**

```
text
MODULE file_io:
    CONSTANTS:
        DATA_DIR        = <script_directory> / "data"
        INVENTORY_FILE  = DATA_DIR / "records.csv"
        BORROWINGS_FILE = DATA_DIR / "borrowings.csv"
        ACCOUNTS_FILE   = DATA_DIR / "staff_accounts.csv"
        MISSING_FILE    = DATA_DIR / "missing_requests.csv"
        LOG_FILE        = DATA_DIR / "activity_log.txt"
        INVENTORY_FIELDS = ["asset_tag", "item", "category", "condition", "status"]
        BORROWING_FIELDS = ["uid", "asset_tag", "item", "borrower_id", "borrower_name",
                            "group", "borrowed_at", "returned_at", "return_condition", "status"]
        ACCOUNT_FIELDS   = ["username", "salt", "password_hash"]
        MISSING_FIELDS   = ["item_name", "times_requested", "last_requested"]
        TABLES = {
            "items":      (INVENTORY_FILE,  INVENTORY_FIELDS, "asset_tag", ("condition",)),
            "borrowings": (BORROWINGS_FILE, BORROWING_FIELDS, "uid",       ()),
            "accounts":   (ACCOUNTS_FILE,   ACCOUNT_FIELDS,   "username",  ()),
            "missing":    (MISSING_FILE,    MISSING_FIELDS,   "item_name", ("times_requested",))
        }
    FUNCTION now_text():
        RETURN current datetime formatted as "YYYY-MM-DD HH:MM:SS"
    FUNCTION backup_damaged_file(path):
        stamp  = current datetime formatted as "%Y%M%d_%H:%M:%S"
        backup = path.with_name(path.name + "." + stamp + ".bak")
        TRY
            write bytes of path to backup
        CATCH OSError
            RETURN NULL
        RETURN backup.name
    FUNCTION load_table(path, fields, key_field, int_fields):
        records = empty dictionary
        TRY
            OPEN path as UTF-8 CSV DictReader
                IF reader.fieldnames != fields THEN
                    RAISE ValueError("header mismatch")
                FOR each (line_number, row) starting at line 2:
                    IF NULL in row keys OR NULL in row values THEN
                        RAISE ValueError("wrong column count or missing value")
                    FOR each column IN int_fields:
                        TRY converting row[column] to integer
                        CATCH ValueError -> RAISE ValueError("not a whole number")
                    key = row[key_field]
                    IF key IS EMPTY OR key IN records THEN
                        RAISE ValueError("missing or repeated key")
                    records[key] = copy of row
        CATCH FileNotFoundError
            RETURN ({}, "missing", "No File '<name>' found. Starting empty.")
        CATCH (ValueError, csv.Error, OSError) AS err
            backup = CALL backup_damaged_file(path)
            saved  = " A copy was kept as <backup>." IF backup ELSE ""
            RETURN ({}, "damaged", "'<name>' is damaged (<err>).<saved> Starting with an empty list.")
        RETURN (records, "ok", NULL)
    FUNCTION save_table(path, fields, records):
        temp = path.with_name(path.name + ".tmp")
        TRY
            ensure DATA_DIR exists
            OPEN temp for writing UTF-8 CSV
                write header = fields
                FOR each record IN records.values():
                    write record row
            atomically replace path with temp
        CATCH OSError AS error
            TRY deleting temp (ignore_missing=True) CATCH OSError -> pass
            RETURN "Could not save '<name>' (<error>). Close it in other programs, such as Excel, and try again."
        RETURN NULL
    FUNCTION load_all():
        data = {}, notes = []
        FOR each (name, (path, fields, key, ints)) IN TABLES:
            (records, status, message) = CALL load_table(path, fields, key, ints)
            data[name] = records
            IF status == "damage" THEN APPEND (message, "bold red") to notes
            IF status == "missing" AND name == "items" THEN APPEND (message, "yellow") to notes
        RETURN (data, notes)
    FUNCTION save_all(data):
        errors = []
        FOR each (name, (path, fields, _key, _ints)) IN TABLES:
            error = CALL save_table(path, fields, data[name])
            IF error IS NOT NULL THEN APPEND error to errors
        RETURN errors
    FUNCTION log_event(action, **details):
        pairs = join "key = value(spaces->'_')" for (key, value) in details
        line  = rstrip(now_text() + " | " + action + " " + pairs)
        TRY
            ensure LOG_FILE parent directory exists
            OPEN LOG_FILE in append mode (UTF-8)
                write line + newline
        CATCH OSError
            pass
    FUNCTION read_log():
        TRY
            OPEN LOG_FILE (UTF-8)
            RETURN list of lines with trailing newlines stripped
        CATCH FileNotFoundError
            RETURN []
        CATCH (OSError, UnicodeDecodeError)
            RETURN ["The activity log cannot be read. It must haver been encoded in another format"]
```

---

**3. `main.py` — Constants, Helpers, Features & Menu Loop**

**3A. Configuration & Constants**

```
text
MODULE main:
    IMPORT re, difflib, getpass, hashlib, hmac, secrets
    IMPORT show, clear_screen, banner, panel FROM display
    IMPORT load_all, save_all, log_event, read_log, now_text FROM file_io
    CONSTANTS:
        MAX_ATTEMPTS        = 3
        PASSWORD_MIN_LENGTH = 8
        PBKDF2_ROUNDS       = 200_000
        RECENT_LOG_LINES    = 30
        Statuses: AVAILABLE, BORROWED, MAINTENANCE, PENDING ("PENDING_EVALUATION"), RETURNED
        ITEM_STATUSES  = (AVAILABLE, BORROWED, MAINTENANCE, PENDING)
        STAFF_SETTABLE = (AVAILABLE, MAINTENANCE)
        STATUS_STYLES  = color map for each status
        REPAIR_BELOW = 50
        UID_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
        UID_LENGTH   = 6
        UID_EXAMPLE  = "LAB-7K3M9Q"
        Regex Patterns (used with fullmatch):
            ASSET_TAG_PATTERN   = [A-Z]{2,4}-\d{3}
            ITEM_NAME_PATTERN   = [A-Za-z0-9][A-Za-z0-9 /().+-]{1,39}
            BORROWER_ID_PATTERN = [A-Z0-9][A-Z0-9-]{3,19}
            PERSON_NAME_PATTERN = [A-Za-zÑñ][A-Za-zÑñ .'-]{1,59}
            USERNAME_PATTERN    = [A-Za-z0-9_]{3,20}
            UID_PATTERN         = LAB-[UID_ALPHABET]{6}
        CONDITION_LABELS = ((90, "EXCELLENT"), (70, "GOOD"), (50, "FAIR"), (0, "POOR"))
        CATEGORIES       = ("PERIPHERAL", "COMPONENT", "COMPUTER_UNIT")
        CATEGORY_CHOICES = {"1": "PERIPHERAL", "2": "COMPONENT", "3": "COMPUTER_UNIT"}
        BORROWER_GROUPS  = {"1": "ADMIN/STAFF", "2": "INSTRUCTOR/ORG", "3": "STUDENT"}
        GROUP_ACCESS     = each group maps to set(CATEGORIES)
```

**3B. Input Helpers**

```
text
    FUNCTION pause():
        WAIT for user to press Enter
    FUNCTION first_run_setup(data):
        CALL clear_screen()
        CALL banner("FIRST RUN")
        CALL show("No staff account exist yet. Create the administrator account.")
        CALL create_account(data, "SETUP")
        (references pause without calling it)
    FUNCTION ask_text(prompt, pattern=NULL, upper=False, allow_blank=False, error=...):
        LOOP forever:
            text = collapse whitespace in INPUT(prompt)
            IF upper THEN text = uppercase(text)
            IF text IS EMPTY THEN
                IF allow_blank THEN RETURN ""
                CALL show("' ' This is not a valid input.", "red")
                CONTINUE
            IF pattern IS NOT NULL AND NOT pattern.fullmatch(text) THEN
                CALL show(error + ". You must follow the pattern", "red")
                CONTINUE
            RETURN text
    FUNCTION ask_number(prompt, kind=int, minimum=0, maximum=NULL):
        LOOP forever:
            TRY value = kind(trimmed INPUT(prompt))
            CATCH ValueError -> CALL show("Please enter a valid input...", "red")
            IF value < minimum THEN
                CALL show("The value must be at least " + minimum, "red")
                CONTINUE
            IF maximum IS NOT NULL AND value > maximum THEN
                CALL show("the value must be at most " + maximum, "red")
                CONTINUE
            RETURN value
    FUNCTION ask_yes_no(prompt):
        LOOP forever:
            answer = lowercase(trimmed INPUT(prompt + "[y/n]: "))
            IF answer IN ("y", "yes") THEN RETURN True
            IF answer IN ("n", "no")  THEN RETURN False
            CALL show("Please enter a valid answer...")
    FUNCTION ask_limited(prompt, check_fn, attempts=MAX_ATTEMPTS):
        text = ""
        FOR attempt FROM 1 TO attempts:
            text = collapse whitespace in INPUT(prompt)
            TRY
                RETURN (check_fn(text), text)
            CATCH ValueError AS error
                left = attempts - attempt
                tail = " (<left>) attemp(s) left" IF left > 0 ELSE "..."
                CALL show(error + tail, "red")
        RETURN (NULL, text)
    FUNCTION ask_password(prompt):
        RETURN getpass.getpass(prompt)
    FUNCTION ask_new_password():
        LOOP forever:
            first = CALL ask_password("New password: ")
            IF len(first) < PASSWORD_MIN_LENGTH OR trimmed(first) IS EMPTY THEN
                CALL show("Use at least 8 characters.", "red")
                CONTINUE
            IF first != CALL ask_password("Confirm passowrd: ") THEN
                CALL show("The passowrd sdo not match.", "red")
                CONTINUE
            RETURN first
    FUNCTION ask_choice(prompt, options):
        FOR each (key, label) IN options:
            CALL show("[" + key + "] " + label)
        LOOP forever:
            choice = trimmed INPUT(prompt)
            IF choice IN options THEN RETURN choice
            CALL show("Please choose one of: " + join(options keys), "red")
```

**3C. Check & Data Helpers**

```
text
    FUNCTION find_unit(items, text):
        wanted = lowercase(text)
        IF wanted IS EMPTY THEN RAISE ValueError("blank input")
        tags = sorted list of tag WHERE wanted == item.lower() OR wanted == tag.lower()
        IF tags IS NOT EMPTY THEN RETURN tags
        names = map {lowercase_name: original_name} from items
        close = difflib.get_close_matches(wanted, names, n=1)
        hint  = "Did you mean '<names[close[0]]>'?'" IF close ELSE ""
        RAISE ValueError("'<text>' is not in the inventory. <hint>")
    FUNCTION lookup_borrowing(borrowings, text):
        uid = uppercase(text)
        IF NOT UID_PATTERN.fullmatch(uid) THEN RAISE ValueError("invalid UID")
        record = borrowings.get(uid)
        IF record IS NULL             THEN RAISE ValueError("not found")
        IF record["status"] == RETURNED THEN RAISE ValueError("already returned")
        IF record["status"] == PENDING  THEN RAISE ValueError("waiting for staff evaluation")
        RETURN record
    FUNCTION check_return_item(record, text):
        wanted = lowercase(text)
        IF wanted NOT IN (record["item"].lower(), record["asset_tag"].lower()) THEN
            RAISE ValueError("That is not the equipment borrowed under this UID")
        RETURN True
    FUNCTION condition_label(percent):
        FOR (minimum, label) IN CONDITION_LABELS:
            IF percent >= minimum THEN RETURN label
            RETURN CONDITION_LABELS[-1][1]
    FUNCTION average(*values):
        RETURN sum(values) / len(values) IF values ELSE 0.0
    FUNCTION count_by(records, field):
        count = {}
        FOR each record IN records:
            count[record[field]] = count.get(record[field], 0) + 1
        RETURN count
    FUNCTION new_uid(borrowings):
        LOOP forever:
            code = join UID_LENGTH random chars from UID_ALPHABET using secrets.choice
            IF "LAB-" + code NOT IN borrowings THEN RETURN "LAB-" + code
    FUNCTION hash_password(password, salt=NULL):
        IF salt IS NULL THEN salt = secrets.token_hex(16)
        digest = PBKDF2-HMAC-SHA256(password, bytes_from_hex(salt), PBKDF2_ROUNDS)
        RETURN (salt, digest.hex())
    FUNCTION password_matches(password, account):
        (_salt, digest) = CALL hash_password(password, account["salt"])
        RETURN hmac.compare_digest(digest, account["password_hash"])
    FUNCTION finish_return(data, record, percent):
        item = data["items"].get(record["asset_tag"])
        record["returned_at"]      = record["returned_at"] OR now_text()
        record["return_condition"] = str(percent)
        record["status"]           = RETURNED
        IF item IS NULL THEN RETURN "REMOVED"
        item["condition"] = percent
        item["status"]    = AVAILABLE IF percent >= REPAIR_BELOW ELSE MAINTENANCE
        RETURN item["status"]
    FUNCTION record_missing(data, text):
        name = text.casefold()
        IF NOT ITEM_NAME_PATTERN.fullmatch(name) THEN RETURN
        entry = data["missing"].setdefault(name, {item_name: name, times_requested: 0, last_requested: ""})
        entry["times_requested"] += 1
        entry["last_requested"]   = now_text()
        CALL log_event("MISSING_ITEM", name=name)
    FUNCTION persist(data):
        errors = CALL save_all(data)
        FOR each message IN errors:
            CALL show(" " + message, "bold red")
    FUNCTION parse_condition(text):
        cleaned = trimmed(text with "%" removed)
        TRY value = int(cleaned)
        CATCH ValueError -> RAISE ValueError("Enter condition 0-100")
        IF NOT (0 <= value <= 100) THEN RAISE ValueError("<value> should be from 0 to 100")
        RETURN value
    FUNCTION ask_condition(prompt):
        LOOP forever:
            TRY RETURN parse_condition(INPUT(prompt))
            CATCH ValueError AS error -> CALL show(error, "red")
    FUNCTION check_name_category(items, name, category, ignore_tag=""):
        FOR each (tag, record) IN items:
            IF tag != ignore_tag AND record["item"].lower() == name.lower() THEN
                IF record["category"] != category THEN
                    RAISE ValueError("<item> unit are used in another category...")
                RETURN record["item"]
        RETURN name
    FUNCTION lab_is_open(state):
        IF state["lab_open"] THEN RETURN True
        CALL show("The laboratory is currently closed. Plase see the staff.", "yellow")
        RETURN False
```

**3D. Table Display Helpers**

```
text
    FUNCTION show_inventory(records):
        IF records IS EMPTY THEN
            CALL show("No equipment to show.", "yellow")
            RETURN
        PRINT table header & divider
        FOR each (number, tag) IN sorted(records) starting at 1:
            PRINT formatted row (#, tag, item, category, condition%, status) styled by STATUS_STYLES
        CALL show("<count> record(s).")
    FUNCTION show_borrowings(records):
        IF records IS EMPTY THEN
            CALL show("No borrowing records to show.", "yellow")
            RETURN
        PRINT table header & divider
        ordered = sort records.values() by borrowed_at ascending
        FOR each (number, record) IN ordered starting at 1:
            PRINT formatted row (#, uid, tag, item, borrower_name, borrowed_at, return_condition, status)
        CALL show("<count> record(s)")
    FUNCTION report_line(label, value):
        CALL show("<label padded to 24>: <value>")
    FUNCTION show_available(items):
        groups = {}
        FOR each record IN items.values():
            IF record["status"] == AVAILABLE THEN
                increment count in groups[record["item"]] = [category, count]
            IF groups IS EMPTY THEN
                CALL show("Nothing is available to borrow right now...", "yellow")
                RETURN 0
        PRINT table header & divider
        FOR each (number, name) IN sorted(groups, case-insensitive) starting at 1:
            PRINT formatted row (#, name, category, free_count) in green
        RETURN len(groups)
```

**3E. Public Borrow & Return Flows**

```
text
    FUNCTION borrow_equipment(data, state):
        IF NOT CALL lab_is_open(state) THEN RETURN
        items = data["items"]
        IF NOT CALL show_available(items) THEN RETURN
        (tags, typed) = CALL ask_limited("Equipment to borrow: ", find_unit(items, text))
        IF tags IS NULL THEN
            CALL record_missing(data, typed)
            CALL persist(data)
            CALL show("Too many unknown names...", "yellow")
            RETURN
        name     = items[tags[0]]["item"]
        category = items[tags[0]]["category"]
        CALL show("Found: <name> (<category>)")
        group = BORROWER_GROUPS[CALL ask_choice("Who is borrowing: ", BORROWER_GROUPS)]
        IF category NOT IN GROUP_ACCESS[group] THEN
            CALL show("<group> users cannot borrow <category> equipment.", "red")
            RETURN
        borrower_name = CALL ask_text("Full name: ", PERSON_NAME_PATTERN, ...)
        borrower_id   = CALL ask_text("ID number: ", BORROWER_ID_PATTERN, upper=True, ...)
        holding = any record in data["borrowings"] WHERE borrower_id matches
                  AND item matches (case-insensitive) AND status IN (BORROWED, PENDING)
        IF holding IS NOT EMPTY THEN
            CALL show("You are already borrowing <name> (UID <uid>)...", "red")
            RETURN
        free = [tag for tag in tags if items[tag]["status"] == AVAILABLE]
        IF free IS EMPTY THEN
            CALL show("All <name> units are currently borrowed or unavailable...", "yellow")
            RETURN
        tag = free[0]
        uid = CALL new_uid(data["borrowings"])
        CREATE borrowing record in data["borrowings"][uid] with status = BORROWED, borrowed_at = now_text()
        SET items[tag]["status"] = BORROWED
        CALL persist(data)
        CALL log_event("BORROW", uid=uid, tag=tag, borrower=borrower_id, group=group)
        CALL panel(receipt details, title="BORROWED", style="green")
        CALL show("Keep your UID. You need it to return the equipment.", "bold")
    FUNCTION return_equipment(data, state):
        IF NOT CALL lab_is_open(state) THEN RETURN
        (record, _typed) = CALL ask_limited("Enter your UID: ", lookup_borrowing(data["borrowings"], text))
        IF record IS NULL THEN
            CALL show("Too many invalid UID...", "yellow")
            RETURN
        CALL show("Borrowed: <item> (<asset_tag>)")
        (confirmed, _typed) = CALL ask_limited("Which equipment are you returning? ", check_return_item(record, text))
        IF confirmed IS NULL THEN
            CALL show("The equipment does not match this UID. PLease see the staff.")
            RETURN
        (percent, _typed) = CALL ask_limited("Condition of the equipment ", parse_condition)
        IF percent IS NULL THEN
            record["returned_at"] = now_text()
            record["status"]      = PENDING
            IF item exists in data["items"] THEN item["status"] = PENDING
            CALL persist(data)
            CALL log_event("RETURN_PENDING", uid=record["uid"], tag=record["asset_tag"])
            CALL show("...marked PENDING EVALUATION...", "yellow")
            RETURN
        status = CALL finish_return(data, record, percent)
        CALL persist(data)
        CALL log_event("RETURN", uid=record["uid"], tag=record["asset_tag"], condition=percent, status=status)
        label = CALL condition_label(percent)
        CALL show("Returned in <label> condition (<percent>%). Thank you!", "green")
        IF status == MAINTENANCE THEN
            CALL show("It needs inspection or repair...", "yellow")
```

**3F. Staff Features**

```
text
    FUNCTION view_inventory(data, _state):
        CALL show_inventory(data["items"])
    FUNCTION staff_login(accounts):
        FOR attempt FROM 1 TO MAX_ATTEMPTS:
            username = lowercase(CALL ask_text("Username (Enter to go back): ", allow_blank=True))
            IF username IS EMPTY THEN RETURN NULL
            password = CALL ask_password("Password: ")
            account  = accounts.get(username)
            IF account IS NOT NULL AND CALL password_matches(password, account) THEN
                CALL log_event("LOGIN", user=username)
                RETURN username
            CALL show("Invalid username or password.", "red")
            CALL log_event("LOGIN_FAILED", user=username[:20])
        CALL show("Too many failed attempts.", "yellow")
        RETURN NULL
    FUNCTION create_account(data, by):
        LOOP forever:
            username = lowercase(CALL ask_text("New username: ", USERNAME_PATTERN, ...))
            IF username NOT IN data["accounts"] THEN BREAK
            CALL show("The username is alread Taken.", "red")
        (salt, digest) = CALL hash_password(CALL ask_new_password())
        data["accounts"][username] = {username, salt, password_hash: digest}
        CALL persist(data)
        CALL log_event("ACCOUNT_CREATE", user=username, by=by)
        CALL show("Staff account '<username>' created.", "green")
    FUNCTION firt_run_setup(data):
        CALL clear_screen(), banner("FIRST RUN"), show(...), create_account(data, "SETUP"), pause()
    FUNCTION set_lab(state, is_open):
        word = "OPEN" IF is_open ELSE "CLOSED"
        IF state["lab_open"] == is_open THEN
            CALL show("The lab is already <word>.", "yellow")
            RETURN
        state["lab_open"] = is_open
        CALL log_event("LAB_<word>", by=state["user"])
        CALL show("The lab is now <word>...", "green")
    FUNCTION staff_console(data, state):
        CALL show("staff login")
        user = CALL staff_login(data["accounts"])
        IF user IS NULL THEN RETURN
        state["user"] = user
        TRY
            CALL run_menu("STAFF", STAFF_MENU, data, state, subtitle=status_lambda)
        FINALLY
            CALL log_event("LOGOUT", user=user)
            state["user"] = NULL
        CALL show("LOgged out")
    FUNCTION open_lab(_data, state):  CALL set_lab(state, True)
    FUNCTION close_lab(_data, state): CALL set_lab(state, False)
    FUNCTION search_inventory(data, _state):
        items = data["items"]
        kind  = CALL ask_choice("Search by: ", {"1": Text, "2": Status, "3": Condition below %})
        IF kind == "1" THEN
            text = lowercase(CALL ask_text("Search text: "))
            matches = items where text in tag, item, or category
        ELSE IF kind == "2" THEN
            choose = selected status from ITEM_STATUSES
            matches = items where status == choose
        ELSE
            limit = CALL ask_number("show equipment below(%)", maximum=100)
            matches = items where condition < limit
        CALL show_inventory(matches)
    FUNCTION add_equipment(data, state):
        items = data["items"]
        LOOP forever:
            tag = CALL ask_text("Ask tag...", ASSET_TAG_PATTERN, upper=True, ...)
            IF tag NOT IN items THEN BREAK
            CALL show("<tag> already exist. Use a different tag")
        name     = CALL ask_text("Equipment name: ", ITEM_NAME_PATTERN, ...)
        category = CATEGORY_CHOICES[CALL ask_choice("CATEGORY: ", CATEGORY_CHOICES)]
        TRY name = CALL check_name_category(items, name, category)
        CATCH ValueError AS error -> CALL show(error, "red"); RETURN
        condition = CALL ask_condition("Condition (0-100%): ")
        status    = AVAILABLE IF condition > REPAIR_BELOW ELSE MAINTENANCE
        items[tag] = {asset_tag: tag, item: name, category: category, condition: condition, status: status}
        CALL persist(data)
        CALL log_event("ADD", tag=tag, item=name, condition=condition, by=state["user"])
        CALL show("Added <name> (<tag>) with status (<status>).", "green")
    FUNCTION pick_editable_item(items, action):
        tag = CALL ask_text("Asset tag(Enter to cancel): ", ASSET_TAG_PATTERN, upper=True, allow_blank=True, ...)
        IF tag IS EMPTY THEN RETURN (NULL, NULL)
        item = items.get(tag)
        IF item IS NULL THEN
            CALL show("<tag> does not exist.", "red")
            RETURN (NULL, NULL)
        IF item["status"] IN [BORROWED, PENDING] THEN
            CALL show("<tag> is <status>, so it cannot be <action> now.", "red")
            RETURN (NULL, NULL)
        RETURN (tag, item)
    FUNCTION update_equipment(data, state):
        (tag, item) = CALL pick_editable_item(data["items"], "update")
        IF tag IS NULL THEN RETURN
        field = CALL ask_choice("Field to change: ", {"1": "Name", "2": "Category", "3": "Condition %"})
        TRY
            IF field == "1" THEN
                column = "item"; old = item["item"]
                new = CALL check_name_category(data["items"], ask_text("New name: ", ...), item["category"], tag)
            ELSE IF field == "2" THEN
                column = "category"; old = item["category"]
                new = CATEGORY_CHOICES[CALL ask_choice("New category: ", CATEGORY_CHOICES)]
                CALL check_name_category(data["items"], item["item"], new, tag)
            ELSE
                column = "condition"; old = item["condition"]
                new = CALL ask_condition("New condition (0-100%): ")
        CATCH ValueError AS error -> CALL show(error, "red"); RETURN
        IF new == old THEN
            CALL show("Nothing changed: the new value equals the old one.", "yellow")
            RETURN
        item[column] = new
        CALL persist(data)
        CALL log_event("UPDATE", tag=tag, field=column, old=old, new=new, by=state["user"])
        CALL show("<tag>: <column> changed from <old> to <new>.", "green")
        IF column == "condition" AND new < REPAIR_BELOW AND item["status"] == AVAILABLE THEN
            CALL show("the condition is below 50%. Consider changing the status to MAINTENANCE.")
    FUNCTION change_status(data, state):
        (tag, item) = CALL pick_editable_item(data["items"], "changed")
        IF tag IS NULL THEN RETURN
        options = enumerated STAFF_SETTABLE
        new = options[CALL ask_choice("New status for <tag>: ", options)]
        IF new == item["status"] THEN
            CALL show("<tag> is already <status>")
            RETURN
        old = item["status"]; item["status"] = new
        CALL persist(data)
        CALL log_event("STATUS", tag=tag, old=old, new=new, by=state["user"])
        CALL show("<tag> is now <new>.", "green")
    FUNCTION remove_equipment(data, state):
        (tag, item) = CALL pick_editable_item(data["items"], "removed")
        IF tag IS NULL THEN RETURN
        IF NOT CALL ask_yes_no("Delete <tag> (<item>)?") THEN
            CALL show("Cancelled. No item was deleted")
            RETURN
        DELETE data["items"][tag]
        CALL persist(data)
        CALL log_event("DELETE", tag=tag, item=item["item"], by=state["user"])
        CALL show("<tag> was removed from the library.", "green")
    FUNCTION view_borrowings(data, _state):
        choice = CALL ask_choice("Show: ", {"1": Currently out, "2": Completed returns, "3": All records})
        wanted = status tuple matching choice
        CALL show_borrowings(records in data["borrowings"] with status IN wanted)
    FUNCTION evaluate_pending(data, state):
        pending = records in data["borrowings"] where status == PENDING
        IF pending IS EMPTY THEN
            CALL show("No returns are waiting for evaluation")
            RETURN
        CALL show_borrowings(pending)
        uid = CALL ask_text("UID to evalute(Enter to cancel): ", allow_blank=True, upper=True)
        IF uid IS EMPTY THEN RETURN
        record = pending.get(uid)
        IF record IS NULL THEN
            CALL show("<uid> uid either does not exist or is not waiting for evaluation.", "red")
            RETURN
        percent = CALL ask_condition("condition after inspection (0-100%): ")
        status  = CALL finish_return(data, record, percent)
        CALL persist(data)
        CALL log_event("EVALUATE", uid=uid, tag=record["asset_tag"], condition=percent, status=status, by=state["user"])
        CALL show("Evaluated: <label> (<percent>%). The equipment is now <status>.", "green")
    FUNCTION show_report(data, _state):
        items = list(data["items"].values())
        loans = list(data["borrowings"].values())
        IF items IS EMPTY THEN
            CALL show("There is no equipment to report on.", "yellow")
            RETURN
        compute conditions, weakest (min condition), repair (condition < REPAIR_BELOW), times (count_by loans, "item")
        PRINT summary lines: unit count, average condition, weakest item, below-50% tags, loan count, most borrowed
        PRINT units per status (sorted count_by)
        PRINT units per category (sorted count_by)
    FUNCTION view_missing(data, _state):
        entries = sort data["missing"].values() by times_requested descending
        IF entries IS EMPTY THEN
            CALL show("Nobody has asked for missing equipment yet.")
            RETURN
        PRINT table header, divider, and each (#, item_name, times_requested, last_requested)
    FUNCTION view_log(_data, _state):
        lines = CALL read_log()
        IF lines IS EMPTY THEN
            CALL show("The activity log is empthy...", "red")
            RETURN
        CALL show("Last <min(len, 30)> of len<len> log lines", "green")
        FOR each line IN last RECENT_LOG_LINES of lines:
            CALL show(line)
    FUNCTION add_staff_account(data, state):
        CALL create_account(data, state["user"])
```

**3G. Menu Loop & Program Entry Point**

```
text
    MENUS:
        MAIN_MENU    = {"1": borrow_equipment, "2": return_equipment, "3": staff_console, "0": NULL}
        MENU_ALIASES = {"borrow": "1", "return": "2", "staff": "3", "exit": "0"}
        STAFF_MENU   = {"1": open_lab, "2": close_lab, "3": view_inventory, "4": search_inventory,
                        "5": add_equipment, "6": update_equipment, "7": change_status,
                        "8": remove_equipment, "9": view_borrowings, "10": evaluate_pending,
                        "11": show_report, "12": view_missing, "13": view_log,
                        "14": add_staff_account, "0": NULL}
    FUNCTION run_menu(title, menu, data, state, subtitle=NULL, big=False, aliases=NULL):
        notice = ""
        LOOP forever:
            CALL clear_screen()
            CALL banner(title)
            IF subtitle IS NOT NULL THEN CALL show(subtitle(), "bold")
            CALL show("")
            FOR each (key, (label, _action)) IN menu:
                CALL show("[<key>] <label>")
            IF notice IS NOT EMPTY THEN CALL show(notice, "red")
            choice = lowercase(trimmed INPUT("Choice: "))
            choice = (aliases OR {}).get(choice, choice)
            IF choice NOT IN menu THEN
                notice = "['<choice>' is not a valid choice]"
                CONTINUE
            notice = ""
            (label, action) = menu[choice]
            IF action IS NULL THEN RETURN
            (references clear_screen without calling it)
            IF big THEN CALL banner(label)
            ELSE CALL show("===<UPPER(label)>===", "bold cyan")
            CALL action(data, state)
            CALL pause()
    FUNCTION main():
        (data, notes) = CALL load_all()
        state = {"lab_open": False, "user": NULL}
        CALL log_event("START", items=len(data["items"]), loans=len(data["borrowings"]))
        TRY
            FOR each (text, style) IN notes:
                CALL show(text, style)
            IF notes IS NOT EMPTY THEN CALL pause()
            IF data["accounts"] IS EMPTY THEN CALL first_run_setup(data)
            CALL run_menu("LAB BORROWING", MAIN_MENU, data, state, big=True, aliases=MENU_ALIASES,
                          subtitle=lambda showing OPEN/CLOSED)
        CATCH (KeyboardInterrupt, EOFError)
            CALL show("Program Interrupted.", "Yellow")
        FINALLY
            errors = CALL save_all(data)
            FOR each message IN errors:
                CALL show(message, "bold red")
            IF errors IS EMPTY THEN
                CALL show("Saved <items_count> and <loans_count> loan(s). Goodbye", "green")
    IF __name__ == "__main__" THEN
        CALL main()
```

# Flowchart

![fop final project-2026-12-06-081409.svg](fop_final_project-2026-12-06-081409.svg)

[https://mermaid.ai/d/e7ea1c43-fdec-4e66-90ac-282b620edb8f](https://mermaid.ai/d/e7ea1c43-fdec-4e66-90ac-282b620edb8f)

# Function table and validation rules

Two sections for `docs/design_document.md`, generated from the real code: the function table (all 63 functions) and the validation rules (every field, its regular expression, and examples). The examples were run against the real patterns and functions, so each valid one is accepted and each invalid one is rejected.

## 1. Function table

### How errors are handled (read this first)

An error in this program ends in one of three ways. The "When something goes wrong" column says which one applies.

| Way | What happens | Example |
| --- | --- | --- |
| **Retry in place** | The function shows a message and asks again. It never leaves. | `ask_text`, `ask_number`, `ask_condition` |
| **Retry up to 3 times, then back to the menu loop** | A check function `raise`s `ValueError`; `ask_limited` catches it and asks again. After the third failure it returns `None`, the feature shows a message and `return`s, and `run_menu` (which called the feature) pauses and redraws the menu. | borrowing an unknown name, entering a wrong UID |
| **Stop the feature, back to the menu loop** | The feature shows why and `return`s. Nothing is changed. | refusing to edit a borrowed item |
| **Leave the program safely** | Ctrl+C or Ctrl+D raises `KeyboardInterrupt` / `EOFError`; `main` catches it, and its `finally` block still saves everything. | pressing Ctrl+C anywhere |

So **yes**: the feature functions never crash to the screen. Every failure path ends in a `return`, and the menu loop in `run_menu` carries on. The `ValueError`s that check functions raise are caught by `ask_limited`, `ask_condition`, `add_equipment` or `update_equipment`; none of them reaches `main`.

`show` is the only way the program prints, so it is called by nearly every function and is left out of the "Calls" lists below.

### `display.py`: colour and big titles

Only this file imports Rich and Pyfiglet. Everything here is optional decoration.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `show(message='', style='')` | nothing | Prints one line, in colour when Rich is installed. Markup is switched off, so text such as `[y/n]` prints exactly as written. | **Called by:** nearly every function (it is the only way the program prints)
**Calls:** (nothing of its own) | Nothing can fail here. Without Rich it falls back to a plain `print`. | Print one line of output. |
| `banner(title)` | nothing | Prints a large ASCII title with Pyfiglet, or a plain `=== TITLE ===` line. | **Called by:** `first_run_setup`, `run_menu`
**Calls:** (nothing of its own) | If Pyfiglet is missing, or its font is not found (`FontNotFound` is caught), it prints the plain heading instead. The program never stops. | Show a big section title. |
| `panel(text, title='', style='')` | nothing | Prints text inside a box (Rich) or between two dashed lines (fallback). | **Called by:** `borrow_equipment`
**Calls:** (nothing of its own) | No errors to handle; the fallback is automatic. | Show a boxed message such as the borrowing receipt. |
| `clear_screen()` | nothing | Clears the terminal with Rich, or prints two blank lines without it. | **Called by:** `first_run_setup`, `run_menu`
**Calls:** (nothing of its own) | None. | Start a fresh screen. |

### `file_io.py`: reading and writing files

The only file that opens CSV files and the log.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `now_text()` | text like `2026-12-01 09:15:02` | Reads the clock and formats it. | **Called by:** `borrow_equipment`, `finish_return`, `log_event`, `record_missing`, `return_equipment`
**Calls:** (nothing of its own) | None. | Give the current date and time as text. |
| `backup_damaged_file(path)` | the backup's file name, or `None` | Copies a damaged file, byte for byte, to `<name>.<timestamp>.bak`. | **Called by:** `load_table`
**Calls:** (nothing of its own) | Catches `OSError` (cannot read or write) and returns `None`, so the damaged-file message just leaves out "A copy was kept". It never stops the program. | Keep a safe copy of a damaged data file. |
| `load_table(path, fields, key_field, int_fields=())` | `(records, status, message)`; status is `ok`, `missing` or `damaged` | Reads one CSV file into a dictionary of records keyed by the unique ID. It checks the header, the column count of every row, the number columns, and blank or repeated IDs. | **Called by:** `load_all`
**Calls:** `backup_damaged_file` | Raises `ValueError` itself for a bad header, row, number or ID, then catches it together with `csv.Error` and `OSError`: it backs the file up and returns an empty table with status `damaged`. A missing file (`FileNotFoundError`) returns status `missing`. It never raises to its caller, so the program always starts; `main` shows the note and pauses before the menu appears. | Load one CSV table safely. |
| `save_table(path, fields, records)` | `None` on success, or an error message | Writes the header and every record into `<file>.tmp`, then swaps it in with `replace`, so a failed save never destroys the old file. | **Called by:** `save_all`
**Calls:** (nothing of its own) | Catches `OSError` (file open in Excel, disk full, no permission), deletes the temp file and returns a message. `save_all` collects it and `persist` or `main` show it in red; the program carries on. | Save one table without risking the old file. |
| `load_all()` | `(data, notes)`: all four tables, and `[(text, colour)]` notes | Loops over `TABLES`, loads each table with `load_table`, stores it in `data` under its key, and collects notes for damaged files and a missing inventory file. | **Called by:** `main`
**Calls:** `load_table` | No handling of its own; it relies on `load_table` never raising. | Load every table at startup. |
| `save_all(data)` | list of error messages (empty means all saved) | Loops over `TABLES` and saves each table with `save_table`. | **Called by:** `main`, `persist`
**Calls:** `save_table` | Collects the messages `save_table` returns; it never raises. | Save every table. |
| `log_event(action, **details)` | `True` if written, `False` if not | Builds `timestamp | ACTION key=value ...` and appends it to `activity_log.txt`. Append mode means old lines are never erased. | **Called by:** `add_equipment`, `borrow_equipment`, `change_status`, `create_account`, `evaluate_pending`, `main`, `record_missing`, `remove_equipment`, `return_equipment`, `set_lab`, `staff_console`, `staff_login`, `update_equipment`
**Calls:** `now_text` | Catches `OSError` and returns `False`. No caller checks it, so a failed log write is skipped and the program carries on. | Add one line to the activity log. |
| `read_log()` | list of log lines | Reads `activity_log.txt` into a list of lines without line breaks. | **Called by:** `view_log`
**Calls:** (nothing of its own) | `FileNotFoundError` gives an empty list; `OSError` or `UnicodeDecodeError` gives a one-line list saying the log could not be read. | Read the activity log. |

### `main.py`: input helpers

Every "ask until valid" loop is written once here and reused.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `pause()` | nothing | Waits for Enter so a screen is not wiped before it is read. | **Called by:** `first_run_setup`, `main`, `run_menu`
**Calls:** (nothing of its own) | No handling here. Ctrl+C and Ctrl+D travel up to `main`. | Let the user read before the screen clears. |
| `ask_text(prompt, pattern=None, upper=False, allow_blank=False, error='That is not in the right format.')` | cleaned text (`''` when a blank answer is allowed) | Asks until the answer passes: it trims and collapses spaces, can convert to capitals, rejects blank text (unless allowed) and text that does not fully match the regular expression. | **Called by:** `add_equipment`, `borrow_equipment`, `create_account`, `evaluate_pending`, `pick_editable_item`, `search_inventory`, `staff_login`, `update_equipment`
**Calls:** (nothing of its own) | Never raises. A bad answer shows the error message and asks again, with **no limit** on tries, so the function stays open until it gets a good answer. Ctrl+C and Ctrl+D travel up to `main`. | Ask for text and validate it with a regex. |
| `ask_number(prompt, kind=int, minimum=0, maximum=None)` | a number of the given kind | Asks until the answer converts to a number inside the minimum and maximum. | **Called by:** `search_inventory`
**Calls:** (nothing of its own) | Catches `ValueError` from the conversion, shows a message and asks again (no limit). | Ask for a number within limits. |
| `ask_yes_no(prompt)` | `True` for yes, `False` for no | Asks `prompt [y/n]` until the answer is y, yes, n or no. | **Called by:** `remove_equipment`
**Calls:** (nothing of its own) | Anything else shows "Please answer y or n." and asks again. | Ask a yes/no question. |
| `ask_choice(prompt, options)` | the chosen key (text) | Prints a numbered list from a dictionary and asks until the typed key is one of them. | **Called by:** `add_equipment`, `borrow_equipment`, `change_status`, `search_inventory`, `update_equipment`, `view_borrowings`
**Calls:** (nothing of its own) | Shows "Please choose one of: ..." and asks again. | Ask the user to pick one option. |
| `ask_limited(prompt, check, attempts=MAX_ATTEMPTS)` | `(value, last text typed)`; value is `None` if every attempt failed | Asks up to `attempts` times and passes each answer to a check function, which returns a value or raises `ValueError`. | **Called by:** `borrow_equipment`, `return_equipment`
**Calls:** (nothing of its own) | Catches `ValueError`, shows its message with the attempts left, and asks again. After the last failure it returns `(None, text)`. The caller then shows its own message and `return`s, which takes the user back to the menu loop: `run_menu` pauses, then redraws the menu. | Ask with a limited number of tries. |
| `ask_password(prompt)` | the typed text | Reads a password without showing it (`getpass`). | **Called by:** `ask_new_password`, `staff_login`
**Calls:** (nothing of its own) | None here. In some editor consoles the typing may not be hidden. | Read a password privately. |
| `ask_new_password()` | the new password | Asks for a password twice. It must be at least 8 characters, not only spaces, and both entries must match. | **Called by:** `create_account`
**Calls:** `ask_password` | Too short or not matching: shows a message and asks again (no limit). | Ask for a new password and confirm it. |

### `main.py`: check helpers

Each one returns a good value or raises `ValueError`; `ask_limited` or `ask_condition` catches it.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `find_units(items, text)` | sorted list of matching asset tags | Finds every unit whose name or tag equals the typed text, ignoring case. | **Called by:** `borrow_equipment`
**Calls:** (nothing of its own) | Raises `ValueError` for blank text, or for a name that does not exist (with a "Did you mean ...?" hint when one is close). `ask_limited` catches it and asks again. After 3 failures `borrow_equipment` records the request as missing and returns to the menu. | Look equipment up by name or tag. |
| `lookup_borrowing(borrowings, text)` | the loan record (a dictionary) | Checks the UID format, that the UID exists, and that the loan is still open. | **Called by:** `return_equipment`
**Calls:** (nothing of its own) | Raises `ValueError` for a bad format, an unknown UID, an already-returned loan, or one waiting for staff evaluation. `ask_limited` catches it; after 3 failures `return_equipment` shows a message and returns to the menu. | Find the open loan for a UID. |
| `check_return_item(record, text)` | `True` | Confirms the typed equipment is the item borrowed under that UID. | **Called by:** `return_equipment`
**Calls:** (nothing of its own) | Raises `ValueError` if it does not match. `ask_limited` retries; after 3 failures `return_equipment` returns to the menu and the loan stays open. | Confirm the equipment being returned. |
| `parse_condition(text)` | a whole number from 0 to 100 | Removes `%` signs and converts the text to a whole number between 0 and 100. | **Called by:** `ask_condition`, `return_equipment`
**Calls:** (nothing of its own) | Raises `ValueError` for text that is not a whole number, or a number outside 0-100. In `return_equipment`, `ask_limited` retries and after 3 failures the return becomes PENDING_EVALUATION. In `ask_condition` (staff) it just asks again. | Turn typed text into a valid condition percentage. |
| `ask_condition(prompt)` | a whole number from 0 to 100 | Asks until `parse_condition` accepts the answer. | **Called by:** `add_equipment`, `evaluate_pending`, `update_equipment`
**Calls:** `parse_condition` | Catches `ValueError`, shows its message and asks again (no limit; staff are trusted to keep trying). | Ask staff for a condition percentage. |
| `check_name_category(items, name, category, ignore_tag='')` | the name, spelled the way existing units spell it | Makes sure units that share a name also share a category. | **Called by:** `add_equipment`, `update_equipment`
**Calls:** (nothing of its own) | Raises `ValueError` if another unit with the same name has a different category. `add_equipment` and `update_equipment` catch it, show the message and return to the menu with nothing changed. | Keep one equipment name in one category. |

### `main.py`: data helpers

Small rules that must live in exactly one place.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `condition_label(percent)` | EXCELLENT, GOOD, FAIR or POOR | Walks the condition bands from best to worst. | **Called by:** `evaluate_pending`, `return_equipment`
**Calls:** (nothing of its own) | None. | Name a condition percentage in words. |
| `average(*values)` | a number | Adds the values and divides by how many there are. | **Called by:** `show_report`
**Calls:** (nothing of its own) | No values returns 0 instead of dividing by zero. | Average any number of values. |
| `count_by(records, field)` | dictionary `{value: count}` | Counts records per value of one field. | **Called by:** `show_report`
**Calls:** (nothing of its own) | None. | Count records per group. |
| `new_uid(borrowings)` | text like `LAB-000001` | Finds the highest number among the existing UIDs and returns one more, padded to 6 digits. | **Called by:** `borrow_equipment`
**Calls:** (nothing of its own) | Ignores keys that do not look like UIDs; it cannot fail. | Make the next loan UID. |
| `password_matches(password, account)` | `True` or `False` | Compares the typed password with the stored one (plain text, no hashing library). | **Called by:** `staff_login`
**Calls:** (nothing of its own) | None. | Check a password. |
| `finish_return(data, record, percent)` | the equipment's new status (or `REMOVED`) | Closes the loan (RETURNED, with return time and condition) and sets the equipment's condition and status: AVAILABLE at 50% or more, otherwise MAINTENANCE. | **Called by:** `evaluate_pending`, `return_equipment`
**Calls:** `now_text` | If the equipment record has vanished (only possible after hand-editing the files) it still closes the loan and returns `REMOVED` instead of crashing. | Complete a return; shared by borrowers and staff. |
| `record_missing(data, text)` | nothing | Counts a request for equipment that is not in the inventory, with the time it was last asked. | **Called by:** `borrow_equipment`
**Calls:** `log_event`, `now_text` | Text that is not a plausible equipment name is silently ignored, which keeps junk such as `=cmd` out of the CSV. | Remember what people ask for that we do not have. |
| `persist(data)` | `True` if everything saved, `False` otherwise | Saves all tables now and shows any save error in red. | **Called by:** `add_equipment`, `borrow_equipment`, `change_status`, `create_account`, `evaluate_pending`, `remove_equipment`, `return_equipment`, `update_equipment`
**Calls:** `save_all` | Save errors are shown, not raised. Every caller currently ignores the return value and carries on. | Save after a change. |
| `lab_is_open(state)` | `True` or `False` | Checks the lab state and explains if it is closed. | **Called by:** `borrow_equipment`, `return_equipment`
**Calls:** (nothing of its own) | Closed: shows the message and returns `False`; the caller then returns to the menu. | Gate BORROW and RETURN. |

### `main.py`: table display

Aligned f-string tables; they only print and never change data.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `show_inventory(records)` | nothing | Prints equipment as an aligned table with row numbers. | **Called by:** `search_inventory`, `view_inventory`
**Calls:** (nothing of its own) | An empty table shows "No equipment to show." and stops. | Display equipment records. |
| `show_borrowings(records)` | nothing | Prints loans as an aligned table with row numbers, oldest first. | **Called by:** `evaluate_pending`, `view_borrowings`
**Calls:** (nothing of its own) | An empty table shows "No borrowing records to show." and stops. | Display loan records. |
| `show_available(items)` | how many kinds of equipment are free (0 means none) | Groups the AVAILABLE units by name and prints a table of name, category and how many are free. | **Called by:** `borrow_equipment`
**Calls:** (nothing of its own) | Nothing free: prints "Nothing is available to borrow right now" and returns 0. `borrow_equipment` then stops before asking anything. | Show what can be borrowed right now. |
| `report_line(label, value)` | nothing | Prints one aligned `label : value` line. | **Called by:** `show_report`
**Calls:** (nothing of its own) | None. | Print one line of the report. |

### `main.py`: BORROW and RETURN

The two public commands, each one conversation.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `borrow_equipment(data, state)` | nothing | The whole BORROW conversation: check the lab, show free equipment, ask for the name (3 tries), the borrower type, name and ID, refuse duplicates, then lend the first free unit with a new UID, save, log and print a receipt. | **Called by:** `MAIN_MENU[1]`
**Calls:** `ask_choice`, `ask_limited`, `ask_text`, `find_units`, `lab_is_open`, `log_event`, `new_uid`, `now_text`, `panel`, `persist`, `record_missing`, `show_available` | Never raises. Every refusal shows a message and `return`s: lab closed, nothing available, name unknown 3 times (recorded as missing), group not allowed, already borrowing it, no free unit. Each `return` goes back to `run_menu`, which pauses ("Press Enter to continue") and redraws the menu. | Lend equipment to a borrower. |
| `return_equipment(data, state)` | nothing | The whole RETURN conversation: check the lab, ask the UID (3 tries), the equipment (3 tries) and the condition (3 tries), then close the loan. | **Called by:** `MAIN_MENU[2]`
**Calls:** `ask_limited`, `check_return_item`, `condition_label`, `finish_return`, `lab_is_open`, `log_event`, `lookup_borrowing`, `now_text`, `parse_condition`, `persist` | Never raises. A bad UID or wrong equipment 3 times shows a message and returns to the menu (the loan stays open). Three bad conditions do not count as damage: the loan and equipment become PENDING_EVALUATION for staff. All paths end in `return`, back to `run_menu`. | Take equipment back and record its condition. |

### `main.py`: STAFF

Login, the lab gate and the dashboard features.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `staff_login(accounts)` | the username, or `None` | Asks for a username and password up to 3 times and checks them against the accounts. | **Called by:** `staff_console`
**Calls:** `ask_password`, `ask_text`, `log_event`, `password_matches` | Wrong details show one message that does not say which part was wrong, and log LOGIN_FAILED. After 3 failures, or Enter on the username, it returns `None`; `staff_console` then returns and the user is back at the main menu. | Let staff in. |
| `create_account(data, by)` | nothing | Asks for a username and password and stores the account (password as typed, no hashing). | **Called by:** `add_staff_account`, `first_run_setup`
**Calls:** `ask_new_password`, `ask_text`, `log_event`, `persist` | Loops until the username is valid and unused and the password is accepted. There is no way out except Ctrl+C, which travels up to `main`. | Create a staff account. |
| `first_run_setup(data)` | nothing | Shows a heading and creates the very first staff account. | **Called by:** `main`
**Calls:** `banner`, `clear_screen`, `create_account`, `pause` | No handling of its own; it relies on `create_account`. | Create the first administrator on first run. |
| `staff_console(data, state)` | nothing | Runs the login, then opens the staff dashboard menu. | **Called by:** `MAIN_MENU[3]`
**Calls:** `log_event`, `run_menu`, `staff_login` | A failed login returns to the main menu. A `try/finally` guarantees LOGOUT is logged and `state["user"]` is cleared even if Ctrl+C interrupts the dashboard. | Gate the dashboard behind a login. |
| `set_lab(state, is_open)` | nothing | Sets `state["lab_open"]`, logs LAB_OPEN or LAB_CLOSED and confirms. | **Called by:** `close_lab`, `open_lab`
**Calls:** `log_event` | Already in that state: shows "The lab is already ..." and stops. | Open or close the lending period. |
| `open_lab(_data, state)` | nothing | Calls `set_lab(state, True)`. | **Called by:** `STAFF_MENU[1]`
**Calls:** `set_lab` | See `set_lab`. | Staff: open the lab. |
| `close_lab(_data, state)` | nothing | Calls `set_lab(state, False)`. | **Called by:** `STAFF_MENU[2]`
**Calls:** `set_lab` | See `set_lab`. | Staff: close the lab. |
| `view_inventory(data, _state)` | nothing | Shows every equipment record (F3). | **Called by:** `STAFF_MENU[3]`
**Calls:** `show_inventory` | An empty inventory shows "No equipment to show." | Staff: list all equipment. |
| `search_inventory(data, _state)` | nothing | Finds equipment by text, status or condition below a number, ignoring case (F4). | **Called by:** `STAFF_MENU[4]`
**Calls:** `ask_choice`, `ask_number`, `ask_text`, `show_inventory` | The prompts repeat until valid. No matches shows "No equipment to show." and the function ends. | Staff: search the inventory. |
| `add_equipment(data, state)` | nothing | Asks for tag, name, category and condition, rejects a duplicate tag, stores the record, saves and logs (F2). | **Called by:** `STAFF_MENU[5]`
**Calls:** `ask_choice`, `ask_condition`, `ask_text`, `check_name_category`, `log_event`, `persist` | A taken tag shows a message and asks again. If `check_name_category` raises `ValueError` it is caught, the message is shown and the function returns to the menu with nothing saved. | Staff: add one equipment record. |
| `pick_editable_item(items, action)` | `(tag, item)`, or `(None, None)` | Asks for an asset tag (Enter cancels) and checks it exists and is not out on loan. | **Called by:** `change_status`, `remove_equipment`, `update_equipment`
**Calls:** `ask_text` | Blank, unknown tag, or a BORROWED / PENDING_EVALUATION item: shows why and returns `(None, None)`. The three callers check for it and `return` to the menu. | Choose an equipment record that may be changed. |
| `update_equipment(data, state)` | nothing | Changes the name, category or condition of one record (F5). The new value is checked first and applied last. | **Called by:** `STAFF_MENU[6]`
**Calls:** `ask_choice`, `ask_condition`, `ask_text`, `check_name_category`, `log_event`, `persist`, `pick_editable_item` | A `ValueError` from the checks is caught, shown, and the function returns with no change. A value equal to the old one shows "Nothing changed" and returns. | Staff: edit one field of a record. |
| `change_status(data, state)` | nothing | Switches an item between AVAILABLE and MAINTENANCE. | **Called by:** `STAFF_MENU[7]`
**Calls:** `ask_choice`, `log_event`, `persist`, `pick_editable_item` | Unknown or out-on-loan item: handled by `pick_editable_item`. Same status: shows a message and returns. | Staff: set an item's status. |
| `remove_equipment(data, state)` | nothing | Deletes a record after a yes/no confirmation (F6). | **Called by:** `STAFF_MENU[8]`
**Calls:** `ask_yes_no`, `log_event`, `persist`, `pick_editable_item` | Answering n shows "Cancelled. Nothing was deleted." An unknown tag or an item on loan is refused by `pick_editable_item`. | Staff: delete a record. |
| `view_borrowings(data, _state)` | nothing | Shows currently-out loans, completed returns, or all loans. | **Called by:** `STAFF_MENU[9]`
**Calls:** `ask_choice`, `show_borrowings` | An empty selection shows "No borrowing records to show." | Staff: review loans. |
| `evaluate_pending(data, state)` | nothing | Lists returns marked PENDING_EVALUATION, asks for a UID and an inspected condition, then finishes the return. | **Called by:** `STAFF_MENU[10]`
**Calls:** `ask_condition`, `ask_text`, `condition_label`, `finish_return`, `log_event`, `persist`, `show_borrowings` | Nothing pending, or a UID that is not pending: shows a message and returns. Enter on the UID cancels. | Staff: decide the condition of an unrated return. |
| `show_report(data, _state)` | nothing | Prints the summary: units, average and lowest condition, units below 50%, loans, most borrowed, units per status and per category (F7). | **Called by:** `STAFF_MENU[11]`
**Calls:** `average`, `count_by`, `report_line` | No equipment: shows a message and returns instead of dividing by zero. | Staff: summary statistics. |
| `view_missing(data, _state)` | nothing | Shows requested-but-missing equipment, most requested first. | **Called by:** `STAFF_MENU[12]`
**Calls:** (nothing of its own) | Empty: shows "Nobody has asked for missing equipment yet." | Staff: see what people want that is not stocked. |
| `view_log(_data, _state)` | nothing | Shows the last 30 lines of the activity log. | **Called by:** `STAFF_MENU[13]`
**Calls:** `read_log` | Empty log shows "The activity log is empty." | Staff: read the activity log. |
| `add_staff_account(data, state)` | nothing | Calls `create_account` for the logged-in user. | **Called by:** `STAFF_MENU[14]`
**Calls:** `create_account` | See `create_account`. | Staff: add another account. |

### `main.py`: menu loop and `main`

The loop that runs both menus, and the program's entry point.

| Function and parameters | Returns | What it does | Where it connects | When something goes wrong | One-line purpose |
| --- | --- | --- | --- | --- | --- |
| `run_menu(title, menu, data, state, subtitle=None, big=False, aliases=None)` | nothing | Draws a numbered menu, reads a choice, runs the matching function with `(data, state)`, pauses, and repeats until the `0` entry is chosen (F1). | **Called by:** `main`, `staff_console`
**Calls:** `banner`, `clear_screen`, `pause` | An invalid choice sets a red notice and redraws the menu; the loop never exits on bad input. Only the `0` entry leaves it. The feature functions it calls never raise; Ctrl+C travels up to `main`. | Run a menu until the user leaves it. |
| `main()` | nothing | Loads the data, runs first-run setup if needed, runs the main menu, and always saves on the way out. | **Called by:** `if __name__ == "__main__"` at the bottom of the file
**Calls:** `first_run_setup`, `load_all`, `log_event`, `pause`, `run_menu`, `save_all` | Catches `KeyboardInterrupt` and `EOFError` (Ctrl+C / Ctrl+D) and shows "Program interrupted". The `finally` block still saves every table and logs EXIT, so an interruption loses nothing. | Start, run and safely end the program. |

## 2. Validation rules

Validation happens in three layers, in this order:

1. **Cleaning.** `ask_text` trims the text and collapses repeated spaces, and converts to capitals when asked to.
2. **Format.** The cleaned text must fully match a regular expression (`re.fullmatch`), or pass a rule such as "a number from 0 to 100".
3. **Meaning.** The value must make sense against the data: the equipment must exist, the tag must be unused, the item must not be out on loan.

### 2.1 Fields checked with a regular expression

Examples marked "becomes ..." are accepted only because cleaning runs first. For instance `mou-006` does not match the pattern as typed, but it matches after conversion to capitals.

| Field | Where it is asked | Cleaning before the check | Regular expression | What it accepts | Valid examples | Invalid examples | Message shown |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Asset tag** | `add_equipment`, `pick_editable_item` (used by update, status, remove) | extra spaces collapsed, **converted to capitals** | `[A-Z]{2,4}-\d{3}` | 2 to 4 letters, a hyphen, exactly 3 digits | `MOU-006`
`mou-006` (typed in lowercase, becomes `MOU-006`)
`AB-123` | `M-001` (only 1 letter)
`MOUSE-001` (5 letters)
`MOU-1` (needs 3 digits)
`MOU001` (no hyphen)
`MOU-0061` (4 digits) | `Use 2-4 letters, a hyphen and 3 digits, like MOU-006.` (when adding) / `Tags look like MOU-006.` (when picking) |
| **Equipment name** | `add_equipment`, `update_equipment`; also checked in `record_missing` | extra spaces collapsed; capitals kept as typed | `[A-Za-z0-9][A-Za-z0-9 /().+-]{1,39}` | 2 to 40 characters; starts with a letter or digit; then letters, digits, spaces and `/ ( ) . + -` | `Mouse`
`I/O cable`
`CPU fan (RGB)`
`USB-C hub` | `M` (only 1 character)
`-Mouse` (starts with a symbol)
`Mouse!` (`!` is not allowed)
`=cmd` (starts with `=`)
`aaaaaaaa... (41 chars)` (41 characters) | `Use 2-40 letters, digits and / ( ) . + -`. In `record_missing` a failing name is silently ignored. |
| **Borrower ID number** | `borrow_equipment` | extra spaces collapsed, **converted to capitals** | `[A-Z0-9][A-Z0-9-]{3,19}` | 4 to 20 characters; starts with a letter or digit; then letters, digits or hyphens | `2021-00123`
`abc1234` (becomes `ABC1234`)
`AB-1` | `123` (only 3 characters)
`-2021` (starts with a hyphen)
`2021 123` (contains a space)
`12_34` (underscore not allowed)
`AAAAAAAAAAAAAAAAAAAAA` (21 characters) | `Use 4-20 letters, digits or hyphens.` |
| **Person's full name** | `borrow_equipment` | extra spaces collapsed; capitals kept | `[A-Za-zÑñ][A-Za-zÑñ .'-]{1,59}` | 2 to 60 characters; starts with a letter (including Ñ and ñ); then letters, spaces, `.` `'` `-` | `Juan Dela Cruz`
`Niño O'Brien-Reyes`
`Al` | `J` (only 1 character)
`J0hn` (contains a digit)
`Juan_Cruz` (underscore not allowed)
`=Juan` (starts with `=`)
`XXXXXXXX... (61 chars)` (61 characters) | `Use letters, spaces, . ' - only.` |
| **Staff username** | `create_account` (stored in lowercase) | extra spaces collapsed; checked as typed, then converted to lowercase | `[A-Za-z0-9_]{3,20}` | 3 to 20 letters, digits or underscores | `admin`
`staff_01`
`Abc` (stored as `abc`) | `ab` (only 2 characters)
`my name` (contains a space)
`admin!` (`!` is not allowed)
`aaaaaaaaaaaaaaaaaaaaa` (21 characters) | `Use 3-20 letters, digits or _.` |
| **UID** | `lookup_borrowing` (RETURN) | extra spaces collapsed, **converted to capitals** (inside the check) | `LAB-\d{6}` | `LAB-` followed by exactly 6 digits | `LAB-000001`
`lab-000123` (becomes `LAB-000123`) | `LAB-1234` (only 4 digits)
`LAB-ABC123` (letters instead of digits)
`000001` (no `LAB-` prefix)
`LAB-0000001` (7 digits) | `That is not a valid UID (example: LAB-000123).` A correct format is not enough: the UID must also exist and be open. |

### 2.2 Other validation rules

| Rule | Where | What must be true | Valid examples | Invalid examples | Message shown |
| --- | --- | --- | --- | --- | --- |
| **Condition percentage** | `parse_condition`; asked in `return_equipment` (3 tries) and `ask_condition` (staff, no limit) | A whole number from 0 to 100. `%` signs are ignored. | `85`, `85%`, `85 %`, `0`, `100` | `abc` (not a number), `8.5` (not whole), `101` and `-5` (out of range), blank | `Enter the condition as a number from 0 to 100, for example 85.` / `The condition must be between 0 and 100.` |
| **New staff password** | `ask_new_password` | At least 8 characters, not only spaces, typed twice with identical results. Spaces inside are allowed. | `Passw0rd!`, `my secret pass` | `short` (5 characters), eight spaces, a confirmation that differs | `Use at least 8 characters.` / `The passwords do not match.` |
| **Menu choice** | `run_menu` | Must be one of the menu's keys. The main menu also accepts the words borrow, return, staff and exit. | `1`, `0`, `10` (staff menu), `exit` (main menu only) | `9`, `abc`, blank, `borrow` inside the staff dashboard | `'9' is not a valid choice. Try again.` (shown above the redrawn menu) |
| **Option from a list** | `ask_choice`: borrower type 1-3, category 1-3, field to change, status, search kind | Must be one of the numbers listed. | `2` | `7`, `abc`, blank | `Please choose one of: 1, 2, 3.` |
| **Yes / no** | `ask_yes_no` (delete confirmation) | y, yes, n or no, in any case. | `y`, `No` | `maybe`, blank | `Please answer y or n.` |
| **Whole number in a range** | `ask_number` (search: show equipment below a percentage) | A whole number from the minimum to the maximum (here 0-100). | `60` | `x`, `-1`, `150` | `Please enter a valid int.` / `The value must be at least 0.` / `The value must be at most 100.` |
| **Equipment to borrow** | `find_units` through `ask_limited` (3 tries) | Not blank, and equal to an existing equipment name or asset tag, ignoring case. | `mouse`, `MOU-003` | `rtx 4090` (not stocked), `keyboad` (typo: the message adds `Did you mean 'Keyboard'?`), blank | `'rtx 4090' is not in the inventory.` After 3 failures the last name is saved as a missing request. |
| **Equipment being returned** | `check_return_item` through `ask_limited` (3 tries) | Equal to the item (or its tag) borrowed under that UID, ignoring case. | `Mouse`, `mou-002` | `Monitor` when a mouse was borrowed | `That is not the equipment borrowed under this UID.` |
| **UID is open** | `lookup_borrowing` through `ask_limited` (3 tries) | Correct format, exists, and not already returned or waiting for staff. | an open loan's UID | an unknown UID, a returned one, one waiting for evaluation | `No borrowing was found for that UID.` / `That UID has already been returned.` / `That return is waiting for staff evaluation.` |
| **Asset tag is unused** | `add_equipment` | A new tag must not already be in the inventory. | `MOU-006` when it does not exist | `MOU-001` when it exists | `MOU-001 already exists. Use a different tag.` (asks again) |
| **Username is unused** | `create_account` | A new username must not already exist (compared in lowercase). | `maria` | `Admin` when `admin` exists | `That username is already taken.` (asks again) |
| **Name keeps its category** | `check_name_category` in `add_equipment` and `update_equipment` | Every unit with the same name (ignoring case) must be in the same category. | a second `Mouse` in PERIPHERAL | `mouse` in COMPONENT when `Mouse` is PERIPHERAL | `'Mouse' units are PERIPHERAL. Use the same category or a different name.` (the change is cancelled) |
| **Item can be changed** | `pick_editable_item` (update, status, remove) | The tag must exist and the item must not be BORROWED or PENDING_EVALUATION. | an AVAILABLE or MAINTENANCE item | an unknown tag, a borrowed item | `No equipment with tag X exists.` / `X is BORROWED, so it cannot be updated now.` |
| **Borrower may borrow this** | `borrow_equipment` | The category must be in the borrower group's set in `GROUP_ACCESS` (today every group may borrow everything). | any category, for now | a category removed from a group's set | `STUDENT users cannot borrow COMPUTER_UNIT equipment.` |
| **No duplicate loan** | `borrow_equipment` | A person (by ID number) cannot hold the same equipment name twice. | a first loan of Mouse | a second Mouse by the same ID while the first is open | `You are already borrowing Mouse (UID LAB-000001). Return it first.` |
| **Lab is open** | `lab_is_open` in BORROW and RETURN | Staff must have opened the lab in this run. | lab open | lab closed | `The laboratory is currently closed. Please see the staff.` |
| **Staff login** | `staff_login` (3 tries) | The username must exist and the password must equal the stored one. | the right pair | a wrong password, or an unknown user (the same message for both) | `Invalid username or password.` |

**Two quirks of the condition rule, both harmless here:** every `%` sign is dropped wherever it appears, so `8%5` is read as `85`; and digits from other scripts (for example Arabic-Indic numerals) are accepted as numbers, because Python's `int()` accepts them.

### 2.3 Rules for the data files

| Rule | What is checked when a file is loaded | If it fails |
| --- | --- | --- |
| Header row | exactly the expected column names, in order | file is `damaged` |
| Every row | exactly as many columns as the header, with no cell missing | file is `damaged` (the message names the line) |
| Number columns | `condition` and `times_requested` convert to whole numbers | file is `damaged` (names the line and value) |
| Unique ID | not blank and not repeated (`asset_tag`, `uid`, `username`, `item_name`) | file is `damaged` (names the line) |
| Encoding | UTF-8; a byte-order mark added by Excel is tolerated | file is `damaged` |

A `damaged` file is copied to `<name>.<timestamp>.bak`, the table starts empty, and a red note is shown before the menu. A `missing` file simply starts empty (a yellow note is shown only for `records.csv`).

**What loading does not check:** it does not check that a `condition` is between 0 and 100, or that a `status` or `category` is one of the allowed words. Those are enforced when data is *entered* through the program, so a hand-edited file could still hold such values.