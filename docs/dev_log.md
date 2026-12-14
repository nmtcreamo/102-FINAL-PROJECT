# dev_log

Created: December 7, 2026 1:27 AM

## WEEK  15 ENTRY 1

Built: Started conceptualizing the project. I have pick the computer laboratory system since it felt easy for me

Problem:  The resources and the hardware I will be needing to build the project. I have faced this issue since all my devices are either to low specs to run code editors or device’s broken

Fix: Borrowed my mom’s laptop. It’s not that good but it works and I can code in it

Learned: N/A

Next:Start learning REGEX

## Week 15, Entry  2

Built:  tried to run the program in cli and learn with the new idea of seeing the output in command prompt rather than in the small terminal inside vs studio.  I built the show_inventory function around this time

problems: didn’t know how to properly start since It’s my first time building a project like this and I had a hard time in FILE_IO since at that time I just only finished reading the module given to us. Recieved error like this:

- raise ValueError("line {line_number} has the wrong number of columns or does not have any value")
    - this is triggered when value an  column doesn’t match
- raise ValueError(f"line {line_number}: missing or reapeated {key_field} '{key}'")
    - This will be triggered if there’s a duplicate in the key

fix: 

- Make sure CSV header contains the exact column names expected by the program, in the correct order. We can do this by preventing any input of wrong format of information. Preventiion will b edone in main,py
- Incorrect number of columns: Ensures every row has exactly the same number  of columns as the header and that no required values are missing. If there were any missing file then I would need to find a way to handle that error.
- Missing or duplicate key: Make sure every recordhas a unique identifier, such as an asset tag, UID, or username.

Learned:  I learned how to manage csv files and how I should handle errors in this module. I also learned how the data flows in this part and It’s quite interesting for me since I didn’t expect it to stored when the code run.   Still need to study about it. MIght read more of the lesson’s documentation

Next: Need to study about the module that I will import for the project. Currently thinking of importing rich and pyfiglet as my design

## WEEK 15, Entry 3

Built: Display of the program by uisng pyfiglet and  rich  module

problem: Some of the syntax of the code is new to mee so I only limit the external library function that I will be using. Also face a problem where if I am running the computer’s venv, the display doesn’t work

Fix: Only use the necessary  functions for disaplay.  For the display, if import fail then function will activate a part of the code that only runs when import fail

Learned: Should always think about error handling and how one error could affect the rest of the problem

Next: should focus on the functions inside [main.py](http://main.py) 

## WEEK 16, Entry  1

Build: I started experimenting with running my program through the Command Prompt instead of relying on the small terminal inside Visual Studio Code. During this stage, I developed a basic menu system using `run_menu()` and created the `show_inventory()` function to display the available equipment in an organized table.

I also managed to implement the Add Equipment function. It allows the user to enter an asset tag, equipment name, category, and condition. I added basic input validation to prevent duplicate asset tags and ensure that equipment sharing the same name belongs to the same category.

For testing purposes, I temporarily modified the main menu to include only three options: View Inventory, Add Equipment, and Save and Exit.

Problems: Since this was my first time building a project of this kind, I initially had a hard time figuring out how to organize the functions and connect them to the menu system. I also struggled with understanding how to pass data between functions and access records from nested dictionaries.

Another challenge was implementing input validation, particularly when checking whether an asset tag already existed or whether an equipment name was registered under a different category.

FIx:

- Used `run_menu()` to organize the available operations and execute the corresponding function based on the user's selection.
- Implemented `ask_text()` to validate equipment names and asset tags using regular expressions.
- Added a loop to prevent duplicate asset tags. If the entered tag already exists, the program asks for another one.
- Created `check_name_category()` to ensure that equipment with the same name belongs to the same category.
- Used `show_inventory()` to display the equipment records one at a time through a `for` loop.

Learned:

I learned how to create a basic menu-driven program and how to connect individual functions to menu selections. I also became more familiar with nested dictionaries and how to retrieve specific equipment records using their asset tags.

One thing I found interesting was how the `show_inventory()` function could organize the records into a table instead of simply printing the entire dictionary.

Next:

I want to improve the appearance of my Command Prompt interface. I'm currently considering importing **Rich** and **Pyfiglet** to add colors, panels, and larger text displays. I also need to continue developing the other inventory-related functions.

## WEEK 16, Entry 3

Build:

I started working on the backend of my program, particularly the functions responsible for reading and writing CSV files. I implemented `load_table()`, `load_all()`, `save_table()`, and `save_all()` to manage the records stored in the different CSV files.

I also added a basic error-handling mechanism for damaged or missing files. This includes checking whether the CSV headers match the expected fields, whether each row has the correct number of columns, and whether the records have unique identifiers.

Lastly, I started implementing an activity logging system using `log_event()` and `read_log()`. This allows the program to record certain activities, such as adding new equipment, and retrieve previously recorded events.

Problems:

I had a difficult time understanding how CSV files are processed and how their contents are transferred into Python dictionaries. Since I had only recently finished studying the module provided to us, I was still unfamiliar with some of the functions and methods used in file handling.

I also encountered several errors while validating the CSV records, particularly:

- **Incorrect CSV header:**
    
    ```python
    raise ValueError(    "the header of the file is not what was expected")
    ```
    
    This occurs when the column names or their arrangement do not match the expected header.
    
- **Incorrect number of columns:**
    
    ```python
    raise ValueError(    "line {line_number} has the wrong number of columns...")
    ```
    
    This occurs when a row contains an incorrect number of columns or missing values.
    
- **Missing or duplicated identifiers:**
    
    ```python
    raise ValueError(    f"line {line_number}: missing or repeated {key_field} '{key}'")
    ```
    
    This occurs when a record does not have a unique identifier, such as an asset tag, UID, or username.
    

Fix:

- Compared the CSV headers against the expected field names using `reader.fieldnames`.
- Added checks to ensure that each row contains the correct number of columns and does not have missing values.
- Implemented a validation process to prevent missing or duplicated identifiers.
- Used `try-except` blocks to handle errors encountered while reading CSV files.
- Implemented a backup mechanism for damaged CSV files.
- Used a temporary `.tmp` file when saving records before replacing the original CSV file. This helps prevent an unsuccessful saving operation from destroying the previous data.
- Added `log_event()` to record activities and `read_log()` to retrieve the recorded events.

Learned

I learned how to manage CSV files and how to handle different errors that may occur when reading and writing data. I also gained a better understanding of how the program loads and organizes information.

One of the most interesting things I learned was how `load_all()` works together with `load_table()`. When the program starts, `load_all()` calls `load_table()` to read the contents of each CSV file and organize them into nested dictionaries.

For example, the inventory records are stored in this format:

```python
data = {
    "items": {
        "MOU-001": {
            "asset_tag": "MOU-001",
            "item": "Mouse",
            "category": "PERIPHERAL",
            "condition": 90,
            "status": "AVAILABLE"
        },
        "MOU-002": {
            "asset_tag": "MOU-002",
            "item": "Mouse",
            "category": "PERIPHERAL",
            "condition": 80,
            "status": "MAINTENANCE"
        }
    }
}
```

I also learned how `save_all()` reverses this process by writing the records from the dictionaries back into their respective CSV files.

Lastly, I became more familiar with activity logging and how it can help monitor the operations performed within a program.

### **Next:**

I need to continue testing the CSV handling functions, particularly how they respond to missing, damaged, or inaccessible files. I also want to improve the backup and logging mechanisms and explore how I can make the logged activities easier to view through the program's interface.

## WEEK 17, Entry 1

Built:

I continued developing the menu system and started implementing more inventory management functions. I expanded the temporary main menu to include View Inventory, Add Equipment, Search Inventory, Update Equipment, Change Status, and Remove Equipment.

I also developed several supporting functions, such as `pick_editable_item()`, which helps retrieve a specific equipment record before modifying or removing it. I also worked on `check_name_category()` to ensure that equipment with the same name belongs to the same category.

During this stage, I implemented the following functions:

- `search_inventory()`
- `update_equipment()`
- `change_status()`
- `remove_equipment()`
- `pick_editable_item()`
- `persist()`

Problems:

I encountered some difficulties connecting the helper functions to the main operations. In particular, I had trouble accessing the correct records inside the nested dictionaries and passing the correct arguments to functions.

I also struggled with understanding how helper functions could return information or raise exceptions that would then be handled by the function calling them.

Fix:

- Used `pick_editable_item()` to retrieve the selected equipment record before performing an update, status change, or removal.
- Used `check_name_category()` to validate equipment names and prevent inconsistent categories.
- Added `try-except` blocks to catch `ValueError` exceptions raised by validation functions.
- Used `persist()` to save changes after modifying the inventory.
- Connected the new functions to the menu using the menu dictionary.

Learned:

I learned more about how functions depend on one another and how helper functions can simplify the main operations. I also understood why some functions return a value while others raise an error that must be caught by their callers.

One important realization was that I could use one helper function, `pick_editable_item()`, for multiple operations instead of repeating the same asset tag validation and record retrieval process.

I also started thinking about improving the condition update process. One idea I considered was using a ternary operator to automatically update the equipment status depending on its condition.

Next:

I need to continue testing the new inventory management functions, especially how they modify and delete records. I also need to check whether the equipment status should automatically change when its condition falls below the repair threshold.

## WEEK 16, ENTRY 4

built:

After developing the additional inventory management functions, I tested them through the Command Prompt to see how they would work during actual execution.

I successfully displayed the inventory, which initially contained 36 equipment records. I also managed to add a new equipment record, `RTX-003`, with the name `RTX-4090`, under the COMPONENT category and with a condition of 100%.

I then tested the other inventory operations, including updating equipment details, changing equipment status, and removing equipment. I was able to modify the equipment name and category, adjust its condition, change its status between AVAILABLE and MAINTENANCE, and successfully remove a record from the inventory.

Problems:

While testing the program, I encountered several errors, particularly when accessing nested dictionaries and working with function arguments.

Some of the errors I encountered were:

- **KeyError:** `('items', 'update')`

This happened because I mistakenly accessed the dictionary using a tuple instead of retrieving the inventory dictionary and passing the action separately.

- **KeyError:** `'items'`

This occurred when I accessed `item["items"]` instead of the correct field, `item["item"]`, while checking the equipment category during an update.

- **TypeError:** `'dict' object is not callable`

This happened when I used parentheses to access a dictionary value instead of square brackets.

- **KeyError:** `'item'`

This occurred because I mistakenly accessed `data["item"]` instead of `data["items"]` when retrieving and deleting an equipment record.

These errors interrupted the program during testing, so I had to trace which function was being executed and identify the incorrect dictionary access or operation.

Fix:

- Corrected the dictionary access to use the proper key and structure, such as `data["items"]`.
- Changed the incorrect `item["items"]` reference to `item["item"]`.
- Used square brackets when retrieving values from the `options` dictionary instead of treating it as a function.
- Corrected the inventory dictionary reference in the removal process.
- Reran the program after making corrections to verify whether the functions were working properly.

Learned:

I learned that even a small mistake when accessing a dictionary can interrupt an entire operation. I also became more familiar with the difference between accessing dictionary values using square brackets and calling functions using parentheses.

Another thing I observed was how the different inventory functions affect the same equipment record. For example, changing the equipment's condition does not automatically change its status in my current implementation. Instead, the program displays a warning when the condition falls below 50%, suggesting that the status should be changed to MAINTENANCE.

This made me realize that modifying one field does not necessarily update other related fields unless I explicitly program that behavior.

I also confirmed that the changes made to the inventory were saved and remained available when I ran the program again.

Next:

I need to improve the relationship between equipment condition and status so that the system handles these changes more consistently. I also want to continue testing the search and inventory management functions before moving on to the borrowing, returning, and staff authentication features.

## WEEK 17, Entry 2

**Equipment Condition and Status Refinement**

**Built:**

During this session, I continued developing the laboratory equipment borrowing system, focusing on improving the relationship between equipment condition and status. I reviewed the existing functions responsible for adding, updating, returning, and evaluating equipment to understand how their conditions affect their availability. I also continued refining the inventory management and search functions, particularly how equipment records are retrieved, filtered, and displayed.

I worked on several supporting functions, including `find_unit()`, `check_name_category()`, `update_equipment()`, `change_status()`, and `finish_return()`. These functions are important because they determine how the system identifies equipment, validates changes, and maintains consistent records.

**Problems:**

While reviewing and testing the system, I encountered several issues involving the handling of equipment records and their corresponding statuses. Some functions were not updating or displaying information as expected, particularly when processing returns and evaluating equipment conditions.

I also discovered problems with the borrowing records display and date formatting. These required me to inspect the placement of statements, dictionary references, and how information was saved and retrieved.

**Fix:**

I corrected several issues in the return process, including an incorrect dictionary reference that prevented the equipment record from being accessed properly. I also adjusted the placement of statements inside the borrowing display loop so that each record would be displayed correctly instead of only showing the last entry.

Additionally, I reviewed the condition parsing and pending evaluation logic to improve how the system handles invalid condition inputs and incomplete return assessments.

**Learned:**

I learned that maintaining consistent equipment records requires more than simply updating individual fields. The condition and status of an equipment unit are connected, and changes to one may require corresponding updates to the other.

I also realized that debugging becomes easier when I trace how data moves between functions rather than immediately assuming that the problem lies in the function where it becomes noticeable.

**Next:**

Polishing and searching for bugs

## WEEK 17, Entry 3

**Built**

During this entry, I focused on polishing the existing laboratory equipment borrowing system. Instead of adding new features, I reviewed the current functions and made improvements to their behavior, consistency, and overall usability.

**Problems**

While polishing, I continued checking how different functions interact with one another, particularly when handling equipment information, condition, and status. I also reviewed the existing inventory and search functions to ensure they behaved as expected.

**Fix**

I refined parts of the existing implementation and reviewed areas that needed more consistent handling. My focus was on making the current system more reliable before introducing additional features.

**Learned**

I realized that polishing is an important part of development because having working features does not necessarily mean the system is already reliable. Reviewing how functions interact helps identify inconsistencies that might otherwise become harder to address later.

**5. Next**

Documentation

# WEEK 18

- FILES WILL BE UPLOADED - TODAY IS 12/13/2026