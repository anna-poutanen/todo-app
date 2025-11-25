# **User Manual — SE101 Todo Application**

## **1. Introduction**

This application is a full-stack Todo management system that allows users to create, edit, categorize, and search tasks.
The backend is built using **Flask + MySQL**, and the frontend provides a simple interface to interact with all functions.

This manual explains how to use all features from the perspective of an end user.

---

## **2. System Overview**

The application allows users to:

* Add tasks
* Update tasks
* Delete tasks
* View next pending task
* View tasks due today/tomorrow
* Filter tasks by tags or category
* Set priority: high, medium, low
* Search tasks by name keyword

All actions operate on the logged-in database user (via `CURRENT_USER()`).

---

## **3. Getting Started**

### **3.1 How to Launch the Application**

1. Open a web browser (Chrome recommended).
2. Navigate to the provided local or deployed URL (ex: `http://localhost:5001`).
3. The Home page will display the list of tasks ordered by:

   * Priority (High → Medium → Low)
   * Created time (oldest first)

---

## **4. Features and How to Use Them**

---

## **4.1 Add a New Task**

### **Where:** Home page → “Add Task” form

### **Fields You Must Enter**

* **Task name** (required)
* **Type** (school, personal, misc, etc.)
* **Start date**
* **Due date**
* **Status**
* **Tags** (comma-separated, optional)
* **Priority** (high / medium / low)

### **Result**

If successful, the task appears in your list immediately.

### **Errors you may see**

* *“Task cannot be empty.”*
* *“Task already exists for this user.”*

---

## **4.2 Update an Existing Task**

### **Where:** Click the “Edit” button beside a task

### **What You Can Change**

* Type
* Start date
* Due date
* Done date
* Tags
* Status
* Priority

### **Result**

A message will appear:
**“Task '<name>' updated successfully!”**

If the task doesn't exist, you will see:
**“Task does not exist in list!”**

---

## **4.3 Delete a Task**

### **Where:** Click the red “Delete” button

### **Behavior**

* You will delete the task **by its ID**, not by name.
* If deletion succeeds → you receive a success message
* If the ID is invalid or missing → error is shown

---

## **4.4 View the Next Task**

### **Where:** "Next Task" button

### **Behavior**

Shows the **closest deadline pending task**, using logic:

* Pending status only
* Earliest due date
* If multiple, the earliest created one

If no tasks are pending → the page shows nothing or a placeholder.

---

## **4.5 View Today’s Tasks**

### **Where:** "Today" filter button

Shows all tasks with:

* `due_date = current date`
* Sorted by priority

---

## **4.6 View Tomorrow’s Tasks**

### **Where:** “Tomorrow” button

Shows all tasks where:

* `due_date = current date + 1`

---

## **4.7 Filter by Tags or Type**

### **Where:** Search bar labeled “Filter by tags/type”

### **How It Works**

You can enter:

* A tag (like `home`, `school`, `errands`)
* A type (same format as tags)

The system:

* Converts your input to lowercase
* Checks `tags` field (`FIND_IN_SET`)
* Falls back to matching the `type` column

**Sorting:** high → medium → low priority.

### **Examples**

| Input     | Output                                       |
| --------- | -------------------------------------------- |
| `home`    | Tasks tagged with "home", regardless of type |
| `school`  | All tasks with type "school" OR tag "school" |
| `errands` | All tasks that include this tag              |

### **Errors**

* Empty input → *“Tag must be a non-empty string.”*

---

## **4.8 Search Tasks**

### **Where:** Search bar labeled “Search tasks”

### **Behavior**

* Searches by task name (substring match)
* Case-insensitive

### Example

Searching: **"math"**
Returns:

* “Complete math assignment”

Errors:

* Empty input → “Search query cannot be empty.”

---

## **4.9 Set Priority**

### **Where:** Dropdown or button on each task

### Allowed Values

* high
* medium
* low

If successful, the task updates immediately.

Errors:

* Invalid priority (anything else): raises ValueError
* Task not found: ValueError

---

## **5. Task Ordering Rules**

For all lists (home page, filtered, search), tasks are sorted as:

1. **Priority:** high → medium → low
2. **Created time:** oldest → newest

This ensures urgent tasks always appear first.

---

## **6. Error Handling**

The system provides clear feedback when operations fail.

### **Common Error Messages**

* “Task cannot be empty.”
* “Task already exists for this user.”
* “Task ID must be a positive integer.”
* “Tag must be a non-empty string.”
* “Search query cannot be empty.”
* “Task does not exist in list!”
* “Database error: …”

If any database error occurs (e.g., server down), a generic error message will be displayed.

---

## **7. Saving and Data Persistence**

* All data is stored in a remote MySQL database.
* Each task is automatically tied to the logged-in user via `userid`.
* Closing the browser does **not** delete your tasks.

---

## **8. Troubleshooting**

| Issue                      | Possible Cause      | Solution                                      |
| -------------------------- | ------------------- | --------------------------------------------- |
| Tasks not loading          | MySQL not reachable | Reconnect to VPN / university network         |
| “Task already exists”      | Duplicate task name | Use a unique name per task                    |
| Can’t delete task          | Invalid ID          | Ensure the correct delete button was selected |
| Tag filter returns nothing | No matching tag     | Double-check spelling                         |

