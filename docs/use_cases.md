# Use Cases — To-Do Web Application (Team 5)

This document describes the functional use cases of the Todo backend, based on the implemented features in `todo_backend.py`.

---

# ## **UC1 — Add Task**

**Primary Actor:** User
**Goal:** Add a new task to the user’s task list.

### **Preconditions**

* User is authenticated (identified via `CURRENT_USER()`).
* Task name is non-empty (`add()` validates this).
* Database connection is available.

### **Postconditions**

* A new task row is inserted into the `tasks` table.
* Fields stored:
  `task, type, started, due_date, done, status='pending', priority='medium', tags`
* Task must be unique per user (enforced by code and DB).
* Changes are committed.

---

# ## **UC2 — Update Task**

**Primary Actor:** User
**Goal:** Update an existing task’s properties.

### **Preconditions**

* Task name is non-empty.
* Task exists for the current user.
* Database connection is available.

### **Postconditions**

* The existing task row is updated with new fields.
* Only that user’s task is modified.
* Commit is executed.
* If task does not exist, the system returns a user-friendly message.

---

# ## **UC3 — Delete Task**

**Primary Actor:** User
**Goal:** Delete a task by ID.

### **Preconditions**

* Task ID is a positive integer (`delete()` enforces this).
* Task exists for the authenticated user.
* Database connection is available.

### **Postconditions**

* The task with matching ID is removed from the database.
* Transaction is committed.
* If the task does not exist, a `ValueError` is raised.

---

# ## **UC4 — View Next Pending Task**

**Primary Actor:** User
**Goal:** Retrieve the next task due for completion.

### **Preconditions**

* Database connection is available.
* User exists in the system.

### **Postconditions**

* Returns exactly one task OR `None`.
* No changes are made to the database.
* Task chosen based on:
  `due_date ASC`, then `created_at ASC`, status = `'pending'`.

---

# ## **UC5 — View Today’s Tasks**

**Primary Actor:** User
**Goal:** Retrieve all tasks due today.

### **Preconditions**

* Database connection is available.

### **Postconditions**

* Returns a list of all tasks where `due_date = CURDATE()` for the user.
* No DB changes occur.

---

# ## **UC6 — View Tomorrow’s Tasks**

**Primary Actor:** User
**Goal:** Retrieve tasks due tomorrow.

### **Preconditions**

* Database connection is available.

### **Postconditions**

* Returns all tasks due on `CURDATE() + 1 DAY`.
* No database writes occur.

---

# ## **UC7 — Set Task Priority**

**Primary Actor:** User
**Goal:** Change a task’s priority to high, medium, or low.

### **Preconditions**

* Priority must be one of: `"high"`, `"medium"`, `"low"`.
* Task ID must exist.
* Database connection is available.

### **Postconditions**

* Task priority is updated in the database.
* The change is committed.
* If task not found or priority invalid → `ValueError` raised.

---

# ## **UC8 — Filter Tasks by Tags**

**Primary Actor:** User
**Goal:** Find tasks based on tags OR type.

### **Preconditions**

* Tag string must be non-empty (validated).
* DB connection exists.

### **Postconditions**

* Returns a list of matching tasks.
* Matching is based on:

  * `LOWER(tags)` using `FIND_IN_SET`
  * OR `LOWER(type) = tag`
* Results sorted by priority:
  `"high" → "medium" → "low"`
* No DB changes occur.

---

# ## **UC9 — Search Tasks**

**Primary Actor:** User
**Goal:** Search for tasks by substring.

### **Preconditions**

* Query must be a non-empty string.
* Database connection must be available.

### **Postconditions**

* Returns all tasks matching `%query%` in the task description.
* Results sorted by priority, then creation time.
* No DB changes.

**End of Use Cases!**