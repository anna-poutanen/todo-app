import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# ------------------------------------------------------------
# DATABASE CONNECTION
# ------------------------------------------------------------

def get_connection():
    """Establish and return a MySQL database connection."""
    return mysql.connector.connect(
        host="riku.shoshin.uwaterloo.ca",
        user="a2poutan",          # your database user
        password="PL~12plpl",     # replace with your actual password
        database="SE101_Team_05"  # your database name
    )

# ------------------------------------------------------------
# ADD TASK
# ------------------------------------------------------------

def add(task):
    """
    Add a new unique task (item, type, started, due, done).
    """
    if not task or not task[0].strip():
        raise ValueError("Task cannot be empty.")

    item, type_, started, due, done = task
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Get current DB user
        cursor.execute("SELECT CURRENT_USER();")
        (userid,) = cursor.fetchone()

        # Check if the same task already exists
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE task=%s AND userid=%s;", (item, userid))
        (count,) = cursor.fetchone()
        if count > 0:
            raise ValueError(f"Task '{item}' already exists for this user.")

        # Insert new task
        cursor.execute("""
            INSERT INTO tasks (task, type, started, due_date, done, status, userid)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """, (item, type_, started, due, done, "pending", userid))
        conn.commit()

        return f"Task '{item}' added successfully."

    except Error as e:
        raise RuntimeError(f"Database error: {e}")

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# ------------------------------------------------------------
# UPDATE TASK
# ------------------------------------------------------------

def update(task_id, task_data):
    """
    Update an existing task by ID.
    task_data should be a dict with keys: type, started, due_date, done, priority
    """
    if not isinstance(task_id, int) or task_id <= 0:
        raise ValueError("Task ID must be a positive integer.")

    logger.info("update() called for task_id=%s", task_id)

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT CURRENT_USER();")
        (userid,) = cursor.fetchone()

        # Check if the task exists
        cursor.execute("SELECT task FROM tasks WHERE id=%s AND userid=%s;", (task_id, userid))
        result = cursor.fetchone()
        if not result:
            raise ValueError(f"Task with ID {task_id} does not exist for user {userid}!")

        # Build update query dynamically based on provided fields
        update_fields = []
        update_values = []
        
        if 'type' in task_data:
            update_fields.append("type=%s")
            update_values.append(task_data['type'])
        
        if 'started' in task_data:
            update_fields.append("started=%s")
            update_values.append(task_data['started'])
        
        if 'due_date' in task_data:
            update_fields.append("due_date=%s")
            update_values.append(task_data['due_date'])
        
        if 'done' in task_data:
            update_fields.append("done=%s")
            update_values.append(task_data['done'])
            # Update status based on done
            if task_data['done']:
                update_fields.append("status=%s")
                update_values.append("completed")
            else:
                update_fields.append("status=%s")
                update_values.append("pending")
        
        if 'priority' in task_data:
            update_fields.append("priority=%s")
            update_values.append(task_data['priority'])

        if not update_fields:
            return "No fields to update!"

        # Add task_id and userid to values
        update_values.extend([task_id, userid])

        # Perform update
        query = f"UPDATE tasks SET {', '.join(update_fields)} WHERE id=%s AND userid=%s;"
        cursor.execute(query, update_values)
        conn.commit()

        task_name = result[0]
        return f"Task '{task_name}' updated successfully!"

    except ValueError:
        raise
    except Error as e:
        raise RuntimeError(f"Database error: {e}")
    except Exception as e:
        raise RuntimeError(f"Unexpected error: {e}")

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# ------------------------------------------------------------
# DELETE TASK
# ------------------------------------------------------------

def delete(task_id):
    """Delete a task by ID."""
    if not isinstance(task_id, int) or task_id <= 0:
        raise ValueError("Task ID must be a positive integer.")

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT CURRENT_USER();")
        (userid,) = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) FROM tasks WHERE id=%s AND userid=%s;", (task_id, userid))
        (count,) = cursor.fetchone()
        if count == 0:
            raise ValueError(f"Task with ID {task_id} not found for user {userid}.")

        cursor.execute("DELETE FROM tasks WHERE id=%s AND userid=%s;", (task_id, userid))
        conn.commit()
        return f"Task with ID {task_id} deleted successfully."

    except ValueError:
        raise
    except Exception as e:
        raise RuntimeError(f"Database error: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# ------------------------------------------------------------
# NEXT TASK
# ------------------------------------------------------------

def next_task():
    """Return the next pending task for the user."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT CURRENT_USER();")
        (userid,) = cursor.fetchone()

        cursor.execute("""
            SELECT * FROM tasks 
            WHERE status='pending' AND userid=%s
            ORDER BY due_date IS NULL, due_date ASC, created_at ASC
            LIMIT 1;
        """, (userid,))
        return cursor.fetchone()
    except Exception as e:
        raise RuntimeError(f"Database error: {e}")
    finally:
        cursor.close()
        conn.close()

# ------------------------------------------------------------
# TODAY / TOMORROW TASKS
# ------------------------------------------------------------

def today():
    """
    Get all tasks due today
    Returns a list of tasks that have due_date set to today
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get current user
        cursor.execute("SELECT CURRENT_USER();")
        result = cursor.fetchone()
        userid = result['CURRENT_USER()']
        
        # Get start and end of today
        now = datetime.now()
        start_of_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_today = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Query for tasks due today
        cursor.execute("""
            SELECT id, task, type, started, due_date, done, status, priority, tags, created_at
            FROM tasks
            WHERE userid = %s
              AND due_date IS NOT NULL
              AND due_date >= %s
              AND due_date <= %s
            ORDER BY FIELD(priority, 'high', 'medium', 'low'), due_date ASC;
        """, (userid, start_of_today, end_of_today))
        
        tasks = cursor.fetchall()
        return tasks
        
    except Exception as e:
        raise RuntimeError(f"Database error in today(): {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()


def tomorrow():
    """
    Get all tasks due tomorrow
    Returns a list of tasks that have due_date set to tomorrow
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get current user
        cursor.execute("SELECT CURRENT_USER();")
        result = cursor.fetchone()
        userid = result['CURRENT_USER()']
        
        # Get start and end of tomorrow
        now = datetime.now()
        tomorrow_date = now + timedelta(days=1)
        start_of_tomorrow = tomorrow_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_tomorrow = tomorrow_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Query for tasks due tomorrow
        cursor.execute("""
            SELECT id, task, type, started, due_date, done, status, priority, tags, created_at
            FROM tasks
            WHERE userid = %s
              AND due_date IS NOT NULL
              AND due_date >= %s
              AND due_date <= %s
            ORDER BY FIELD(priority, 'high', 'medium', 'low'), due_date ASC;
        """, (userid, start_of_tomorrow, end_of_tomorrow))
        
        tasks = cursor.fetchall()
        return tasks
        
    except Exception as e:
        raise RuntimeError(f"Database error in tomorrow(): {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# ------------------------------------------------------------
# FILTER BY TAGS
# ------------------------------------------------------------

def filter_by_tags(tag):
    if not isinstance(tag, str) or not tag.strip():
        raise ValueError("Tag must be a non-empty string.")

    tag = tag.strip().lower()

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT CURRENT_USER();")
        result = cursor.fetchone()
        userid = result['CURRENT_USER()']

        # Search in both tags column and type column
        cursor.execute("""
            SELECT id, task, type, started, due_date, done, status, priority, tags, created_at
            FROM tasks
            WHERE userid = %s
              AND (
                    (tags IS NOT NULL AND FIND_IN_SET(%s, REPLACE(LOWER(tags), ' ', '')) > 0)
                    OR LOWER(type) = %s
                  )
            ORDER BY FIELD(priority, 'high', 'medium', 'low'), created_at ASC;
        """, (userid, tag, tag))

        return cursor.fetchall()

    except Exception as e:
        raise RuntimeError(f"Database error: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# ------------------------------------------------------------
# SET PRIORITY
# ------------------------------------------------------------

def set_priority(task_id: int, priority: str):
    connection = get_connection()
    cursor = connection.cursor()
    try: 
        priority = priority.lower() # case insensitive
        if priority not in ("high", "medium", "low"):
            raise ValueError
        # get userid
        cursor.execute("SELECT CURRENT_USER();")
        (userid,) = cursor.fetchone()
        # update the target task with priority
        cursor.execute(
            """
            UPDATE tasks SET priority = %s WHERE id = %s AND userid = %s
            """,
            (priority, task_id, userid)
        )
        # if valid target is not found
        if cursor.rowcount == 0:
            raise ValueError
        # save change
        connection.commit()
    except ValueError:
        raise
    except Exception as e:
        if connection.in_transaction:
            connection.rollback()
        raise RuntimeError(f"Database error: {e}")
    finally:
        if connection and connection.is_connected():
            if cursor:
                cursor.close()
            connection.close()

# ------------------------------------------------------------
# SEARCH_TASKS
# ------------------------------------------------------------

def search_tasks(query: str):
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT CURRENT_USER();")
        result = cursor.fetchone()
        userid = result['CURRENT_USER()']

        # Search in task name, type, and tags
        search_pattern = f"%{query.strip().lower()}%"
        
        cursor.execute("""
            SELECT id, task, type, started, due_date, done, status, priority, tags, created_at
            FROM tasks
            WHERE userid = %s
              AND (
                  LOWER(task) LIKE %s 
                  OR LOWER(type) LIKE %s
                  OR LOWER(tags) LIKE %s
              )
            ORDER BY FIELD(priority, 'high', 'medium', 'low'), created_at ASC;
        """, (userid, search_pattern, search_pattern, search_pattern))

        return cursor.fetchall()

    except Exception as e:
        raise RuntimeError(f"Database error: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()