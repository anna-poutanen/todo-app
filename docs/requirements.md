# To-Do App Function Requirements

**Database:** MySQL
**Table:** `tasks`

---

## Database Schema

| Column       | Type                                | Description                              |
| ------------ | ----------------------------------- | ---------------------------------------- |
| `id`         | INT PRIMARY KEY AUTO_INCREMENT      | Unique task identifier                   |
| `task`       | VARCHAR(255)                        | Task description                         |
| `status`     | VARCHAR(20)                         | Task status (`pending`, `done`, etc.)    |
| `userid`     | VARCHAR(100)                        | Associated user                          |
| `priority`   | VARCHAR(10) DEFAULT `'medium'`      | Priority level (`low`, `medium`, `high`) |
| `tags`       | VARCHAR(255)                        | Comma-separated tags                     |
| `due_date`   | DATE                                | Task due date                            |
| `created_at` | TIMESTAMP DEFAULT CURRENT_TIMESTAMP | Task creation date                       |

---

## General Requirements

* Use **MySQL** for data storage.
* Operate **per user**, using `CURRENT_USER()` as `userid`.
* Handle database connections and cleanup safely.
* Commit all changes that modify the database (`add`, `update`, `delete`).
* Raise appropriate exceptions on invalid input or database errors.
* Return structured JSON data (e.g., dictionaries or lists) suitable for a web frontend or API client.
* Incorporate enhancements: `priority`, `tags`, and `search`.

---

## 1. `add(task, priority='medium', tags=None, due_date=None)`

**Purpose:**
Add a new task to the current user's To-Do list with optional `priority`, `tags`, and `due_date`.

**Requirements:**

* `task` must be a non-empty string.
* Each task must be unique per user.
* Default `status = 'pending'`.
* Default `priority = 'medium'`.
* `tags` are optional and stored as a comma-separated string.
* Must retrieve `CURRENT_USER()` as `userid`.
* Must commit changes to the database.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
SELECT COUNT(*) FROM tasks WHERE task = %s AND userid = %s;
INSERT INTO tasks (task, status, userid, priority, tags, due_date)
VALUES (%s, %s, %s, %s, %s, %s);
```

**Test Cases:**

1. Add a valid new task → success.
2. Add an empty task → `ValueError`.
3. Add duplicate task → `ValueError`.
4. Invalid priority value → `ValueError`.
5. Database failure → `RuntimeError`.

---

## 2. `update(task_id, new_task=None, status=None, priority=None, tags=None, due_date=None)`

**Purpose:**
Update an existing task’s fields such as description, status, priority, tags, or due date.

**Requirements:**

* `task_id` must exist for the user.
* `new_task` (if provided) must be unique.
* Valid statuses: `"pending"`, `"done"`.
* Valid priorities: `"low"`, `"medium"`, `"high"`.
* Must commit changes immediately.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
SELECT COUNT(*) FROM tasks WHERE id = %s AND userid = %s;
UPDATE tasks
SET task = COALESCE(%s, task),
    status = COALESCE(%s, status),
    priority = COALESCE(%s, priority),
    tags = COALESCE(%s, tags),
    due_date = COALESCE(%s, due_date)
WHERE id = %s AND userid = %s;
```

**Test Cases:**

1. Update description only → success.
2. Update priority only → success.
3. Update multiple fields → success.
4. Update invalid or missing task_id → `ValueError`.
5. Duplicate description conflict → `ValueError`.
6. Database failure → `RuntimeError`.

---

## 3. `delete(task_id)`

**Purpose:**
Delete a specific task belonging to the current user.

**Requirements:**

* `task_id` must exist for this user.
* Must commit deletion immediately.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
DELETE FROM tasks WHERE id = %s AND userid = %s;
```

**Test Cases:**

1. Delete existing task → success.
2. Delete non-existent task → `ValueError`.
3. Database failure → `RuntimeError`.

---

## 4. `next()`

**Purpose:**
Retrieve the next **pending** task for the current user.

**Requirements:**

* Only return tasks where `status = 'pending'`.
* Sort by earliest `due_date`, then `created_at`.
* Return one task or `None`.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
SELECT * FROM tasks
WHERE status = 'pending' AND userid = %s
ORDER BY due_date ASC, created_at ASC
LIMIT 1;
```

**Test Cases:**

1. Multiple pending tasks → return earliest.
2. No pending tasks → return `None`.
3. Database failure → `RuntimeError`.

---

## 5. `today()`

**Purpose:**
Retrieve all tasks due **today** for the current user.

**Requirements:**

* Return tasks where `due_date = CURDATE()`.
* Sort by `priority` (high → low) and then by creation date.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
SELECT * FROM tasks
WHERE due_date = CURDATE() AND userid = %s
ORDER BY FIELD(priority, 'high', 'medium', 'low'), created_at ASC;
```

**Test Cases:**

1. Tasks due today exist → return list.
2. No tasks due today → empty list.
3. Database failure → `RuntimeError`.

---

## 6. `tomorrow()`

**Purpose:**
Retrieve all tasks due **tomorrow** for the current user.

**Requirements:**

* Return tasks where `due_date = CURDATE() + INTERVAL 1 DAY`.
* Sort by `priority` and creation date.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
SELECT * FROM tasks
WHERE due_date = CURDATE() + INTERVAL 1 DAY AND userid = %s
ORDER BY FIELD(priority, 'high', 'medium', 'low'), created_at ASC;
```

**Test Cases:**

1. Tasks due tomorrow exist → return list.
2. No tasks due tomorrow → empty list.
3. Database failure → `RuntimeError`.

---

## 7. `set_priority(task_id, priority)`

**Purpose:**
Change the priority level of an existing task.

**Requirements:**

* Valid priorities: `"low"`, `"medium"`, `"high"`.
* Task must exist for this user.
* Must commit immediately.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
UPDATE tasks SET priority = %s WHERE id = %s AND userid = %s;
```

**Test Cases:**

1. Valid update → success.
2. Invalid priority → `ValueError`.
3. Task not found → `ValueError`.
4. Database failure → `RuntimeError`.

---

## 8. `filter_by_tags(tag)`

**Purpose:**
Retrieve all tasks containing a given tag for the current user.

**Requirements:**

* Input `tag` must be a non-empty string.
* Match tasks that contain the tag in their comma-separated list.
* Return results sorted by `priority`.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
SELECT * FROM tasks
WHERE userid = %s AND FIND_IN_SET(%s, REPLACE(tags, ' ', '')) > 0
ORDER BY FIELD(priority, 'high', 'medium', 'low'), created_at ASC;
```

**Test Cases:**

1. Tag found → return all matching tasks.
2. Tag not found → return empty list.
3. Empty tag input → `ValueError`.
4. Database failure → `RuntimeError`.

---

## 9. `search_tasks(query)`

**Purpose:**
Search for tasks that contain the specified text in the description.

**Requirements:**

* `query` must be a non-empty string.
* Perform case-insensitive search using SQL `LIKE`.
* Return sorted list by `priority` and `created_at`.

**SQL Operations:**

```sql
SELECT CURRENT_USER();
SELECT * FROM tasks
WHERE userid = %s AND LOWER(task) LIKE LOWER(CONCAT('%', %s, '%'))
ORDER BY FIELD(priority, 'high', 'medium', 'low'), created_at ASC;
```

**Test Cases:**

1. Search term matches multiple tasks → return all.
2. Search term matches none → empty list.
3. Empty query → `ValueError`.
4. Database failure → `RuntimeError`.

---

## General Notes

* All functions must handle exceptions and close connections properly.
* All operations must be scoped to the current user (`userid`).
* Input validation is required for all user-provided values.
* Functions that modify the database (`add`, `update`, `delete`, etc.) must commit immediately.
* Retrieval functions (`next`, `today`, `tomorrow`, `filter_by_tags`, `search_tasks`) must return structured data ready for display in the Android UI.
* Task ordering should prioritize: **high → medium → low**, then chronological.
* Tags should be stored as comma-separated lowercase strings for consistent filtering.

---