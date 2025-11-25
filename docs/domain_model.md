# **Domain Model — To-Do Web Application (Team 5)**

This domain model represents the conceptual structure of the To-Do application.
It identifies the key entities, their attributes, and the relationships between them.
It focuses on the *problem domain*, not implementation details.

---

## **1. Entities and Attributes**

### **Entity: User**

| Attribute | Description                                  |
| --------- | -------------------------------------------- |
| userid    | Unique identifier for each user              |
| username  | User’s account name                          |
| email     | Contact email (optional for future features) |

---

### **Entity: Task**

| Attribute  | Description                                              |
| ---------- | -------------------------------------------------------- |
| id         | Unique task identifier                                   |
| task       | Text description of the task                             |
| type       | Category/type of the task (e.g., school, work, personal) |
| started    | Date/time when task was started                          |
| due_date   | Deadline for the task                                    |
| done       | Completion timestamp                                     |
| status     | pending/done                                             |
| priority   | low/medium/high                                          |
| tags       | Comma-separated list of tags                             |
| created_at | Timestamp the task was created                           |
| userid     | Foreign key linking the task to the user                 |

---

### **Entity: Priority**

| Attribute | Description                         |
| --------- | ----------------------------------- |
| level     | low, medium, or high                |
| order     | Sorting order (high → medium → low) |

---

### **Entity: Tag**

| Attribute | Description                            |
| --------- | -------------------------------------- |
| tag_name  | A single keyword associated with tasks |

---

## **2. Relationships**

* **User 1 — N Task**
  A user *owns many* tasks.
  Each task *belongs to exactly one* user.

* **Task 1 — 1 Priority**
  Each task has *exactly one* priority level.

* **Task N — M Tag**
  A task can have multiple tags.
  A tag can belong to multiple tasks.
  (Implemented in SQL using comma-separated tags but conceptually N-M.)

* **User interacts with Task**
  Through actions such as *add, update, delete, view, filter, search*.

---

## **3. Domain Model Diagram (Text-Based ER Diagram)**

```
+----------------+           1        N          +----------------+
|     User       |------------------------------>|      Task      |
+----------------+                                +----------------+
| userid (PK)    |                                | id (PK)        |
| username       |                                | task           |
| email          |                                | type           |
+----------------+                                | started        |
                                                   | due_date       |
                                                   | done           |
                                                   | status         |
                                                   | priority       |
                                                   | tags           |
                                                   | created_at     |
                                                   | userid (FK)    |
                                                   +----------------+
                                                              |
                                                              | 1
                                                              | 
                                                              v
                                                   +----------------+
                                                   |    Priority    |
                                                   +----------------+
                                                   | level          |
                                                   | order          |
                                                   +----------------+

                         N                                      M
  +----------------+ <------------ many-to-many ------------> +----------------+
  |      Task      |                                          |      Tag       |
  +----------------+                                          +----------------+
  | id (PK)        |                                          | tag_name (PK)  |
  | tags           |                                          +----------------+
  +----------------+
```

---

## **4. Domain Behaviors (Based on Backend Features)**

* Add a task
* Update a task
* Delete a task
* Retrieve next pending task
* Retrieve tasks due today
* Retrieve tasks due tomorrow
* Filter tasks by tags or type
* Set task priority
* Search tasks by keyword

---

## **5. Explanation of the Domain**

* A **User** is the main actor in the system and owns all tasks.
* A **Task** is the central entity that users manage through add(), update(), delete(), next(), today(), and tomorrow().
* **Priority** influences ordering and filtering of tasks.
* **Tags** allow tasks to be grouped or filtered conceptually, even if implemented as a text field.
* The domain model abstracts away implementation details like MySQL, Flask, and APIs — it only captures the *conceptual structure* of the To-Do system.

---