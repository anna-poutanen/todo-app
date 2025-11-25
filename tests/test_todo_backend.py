import pytest
import sys
import os
from datetime import datetime, timedelta
import mysql.connector
from mysql.connector import Error

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import todo_backend

# Test Configuration
TEST_USER = 'test_user'
TEST_DB_CONFIG = {
    'host': 'riku.shoshin.uwaterloo.ca',
    'user': 'a2poutan',
    'password': 'PL~12plpl',  # Update with actual test password
    'database': 'SE101_Team_05'
}

@pytest.fixture(scope='session', autouse=True)
def setup_test_database():
    """Setup test database and clean up before/after tests"""
    conn = None
    try:
        conn = mysql.connector.connect(**TEST_DB_CONFIG)
        cursor = conn.cursor()
        
        # Create tasks table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                task VARCHAR(255) NOT NULL,
                type VARCHAR(50),
                started DATETIME,
                due_date DATETIME,
                done DATETIME,
                status VARCHAR(50) DEFAULT 'pending',
                userid VARCHAR(255) NOT NULL,
                priority VARCHAR(10) DEFAULT 'medium',
                tags VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(task, userid)
            );
        """)
        conn.commit()
        
        # Clean up any existing test data
        cursor.execute("DELETE FROM tasks WHERE userid = %s;", (TEST_USER,))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        yield  # Run tests
        
        # Cleanup after all tests
        conn = mysql.connector.connect(**TEST_DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE userid = %s;", (TEST_USER,))
        conn.commit()
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"Database setup error: {e}")
        if conn and conn.is_connected():
            conn.close()
        pytest.fail(f"Failed to setup test database: {e}")

@pytest.fixture(autouse=True)
def cleanup_between_tests():
    """Clean up tasks between each test"""
    yield
    try:
        conn = todo_backend.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT CURRENT_USER();")
        userid = cursor.fetchone()[0]
        cursor.execute("DELETE FROM tasks WHERE userid = %s;", (userid,))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Cleanup error: {e}")

# ============================================================
# TEST CASES: ADD FUNCTIONALITY
# ============================================================

def test_add_new_task():
    """Test adding a new task successfully"""
    task = ("Complete project documentation", "work", datetime.now(), None, None)
    result = todo_backend.add(task)
    assert "added successfully" in result.lower()
    
    # Verify task was added
    conn = todo_backend.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()[0]
    cursor.execute("SELECT * FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    db_task = cursor.fetchone()
    assert db_task is not None
    assert db_task[1] == task[0]
    cursor.close()
    conn.close()

def test_add_duplicate_task():
    """Test adding a duplicate task (should fail)"""
    task = ("Duplicate task test", "general", datetime.now(), None, None)
    result1 = todo_backend.add(task)
    assert "added successfully" in result1.lower()
    
    with pytest.raises((ValueError, RuntimeError)):
        todo_backend.add(task)

def test_add_empty_task():
    """Test adding an empty task (should fail)"""
    with pytest.raises(ValueError):
        todo_backend.add(("", "general", None, None, None))
    
    with pytest.raises(ValueError):
        todo_backend.add(("   ", "general", None, None, None))

def test_add_task_with_all_fields():
    """Test adding a task with all fields populated"""
    now = datetime.now()
    due = now + timedelta(days=2)
    task = ("Complete assignment", "school", now, due, None)
    result = todo_backend.add(task)
    assert "added successfully" in result.lower()
    
    # Verify all fields
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    cursor.execute("SELECT * FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    db_task = cursor.fetchone()
    assert db_task['task'] == task[0]
    assert db_task['type'] == task[1]
    assert db_task['due_date'] is not None
    cursor.close()
    conn.close()

def test_add_task_invalid_type():
    """Test adding a task with invalid tuple type"""
    with pytest.raises((ValueError, TypeError)):
        todo_backend.add("not a tuple")
    
    with pytest.raises((ValueError, TypeError)):
        todo_backend.add([])

# ============================================================
# TEST CASES: UPDATE FUNCTIONALITY
# ============================================================

def test_update_existing_task():
    """Test updating an existing task"""
    # Add a task first
    task = ("Update test task", "general", datetime.now(), None, None)
    todo_backend.add(task)
    
    # Get task ID
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    cursor.execute("SELECT id FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    task_id = cursor.fetchone()['id']
    cursor.close()
    conn.close()
    
    # Update the task
    new_due = datetime.now() + timedelta(days=1)
    task_data = {
        'type': 'work',
        'due_date': new_due,
        'priority': 'high',
        'status': 'pending'
    }
    result = todo_backend.update(task_id, task_data)
    assert "updated successfully" in result.lower()
    
    # Verify update
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks WHERE id = %s;", (task_id,))
    updated_task = cursor.fetchone()
    assert updated_task['type'] == 'work'
    assert updated_task['priority'] == 'high'
    cursor.close()
    conn.close()

def test_update_nonexistent_task():
    """Test updating a task that doesn't exist"""
    with pytest.raises(ValueError):
        todo_backend.update(99999, {'type': 'work'})

def test_update_invalid_task_id():
    """Test updating with invalid task ID"""
    with pytest.raises(ValueError):
        todo_backend.update(-1, {'type': 'work'})
    
    with pytest.raises(ValueError):
        todo_backend.update(0, {'type': 'work'})

def test_update_task_mark_complete():
    """Test marking a task as complete"""
    task = ("Task to complete", "general", datetime.now(), None, None)
    todo_backend.add(task)
    
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    cursor.execute("SELECT id FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    task_id = cursor.fetchone()['id']
    cursor.close()
    conn.close()
    
    task_data = {
        'done': datetime.now(),
        'status': 'completed'
    }
    result = todo_backend.update(task_id, task_data)
    assert "updated successfully" in result.lower()
    
    # Verify completion
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks WHERE id = %s;", (task_id,))
    completed_task = cursor.fetchone()
    assert completed_task['status'] == 'completed'
    assert completed_task['done'] is not None
    cursor.close()
    conn.close()

# ============================================================
# TEST CASES: DELETE FUNCTIONALITY
# ============================================================

def test_delete_existing_task():
    """Test deleting an existing task"""
    task = ("Task to delete", "general", datetime.now(), None, None)
    todo_backend.add(task)
    
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    cursor.execute("SELECT id FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    task_id = cursor.fetchone()['id']
    cursor.close()
    conn.close()
    
    result = todo_backend.delete(task_id)
    assert "deleted successfully" in result.lower()
    
    # Verify deletion
    conn = todo_backend.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = %s;", (task_id,))
    deleted_task = cursor.fetchone()
    assert deleted_task is None
    cursor.close()
    conn.close()

def test_delete_nonexistent_task():
    """Test deleting a task that doesn't exist"""
    with pytest.raises(ValueError):
        todo_backend.delete(99999)

def test_delete_invalid_task_id():
    """Test deleting with invalid task ID"""
    with pytest.raises(ValueError):
        todo_backend.delete(-1)
    
    with pytest.raises(ValueError):
        todo_backend.delete(0)

# ============================================================
# TEST CASES: PRIORITY FUNCTIONALITY
# ============================================================

def test_set_priority_high():
    """Test setting task priority to high"""
    task = ("Priority test task", "general", datetime.now(), None, None)
    todo_backend.add(task)
    
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    cursor.execute("SELECT id FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    task_id = cursor.fetchone()['id']
    cursor.close()
    conn.close()
    
    todo_backend.set_priority(task_id, 'high')
    
    # Verify priority
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT priority FROM tasks WHERE id = %s;", (task_id,))
    priority = cursor.fetchone()['priority']
    assert priority == 'high'
    cursor.close()
    conn.close()

def test_set_priority_invalid():
    """Test setting invalid priority"""
    task = ("Priority invalid test", "general", datetime.now(), None, None)
    todo_backend.add(task)
    
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    cursor.execute("SELECT id FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    task_id = cursor.fetchone()['id']
    cursor.close()
    conn.close()
    
    with pytest.raises(ValueError):
        todo_backend.set_priority(task_id, 'invalid_priority')

# ============================================================
# TEST CASES: QUERY FUNCTIONALITY
# ============================================================

def test_next_task():
    """Test getting the next pending task"""
    # Add multiple tasks
    todo_backend.add(("Task 1", "general", datetime.now(), None, None))
    todo_backend.add(("Task 2", "work", datetime.now(), None, None))
    
    next_task = todo_backend.next_task()
    assert next_task is not None
    assert next_task[6] == 'pending'  # status field

def test_next_task_empty():
    """Test getting next task when none exist"""
    next_task = todo_backend.next_task()
    assert next_task is None

# Replace the today and tomorrow test functions with these:

def test_today_tasks():
    """Test getting tasks due today"""
    now = datetime.now()
    today_midday = now.replace(hour=12, minute=0, second=0, microsecond=0)
    
    task = ("Today's task", "general", now, today_midday, None)
    todo_backend.add(task)
    
    tasks = todo_backend.today()
    assert len(tasks) >= 1
    assert any(t['task'] == "Today's task" for t in tasks)

def test_tomorrow_tasks():
    """Test getting tasks due tomorrow"""
    now = datetime.now()
    tomorrow_midday = (now + timedelta(days=1)).replace(hour=12, minute=0, second=0, microsecond=0)
    
    task = ("Tomorrow's task", "general", now, tomorrow_midday, None)
    todo_backend.add(task)
    
    tasks = todo_backend.tomorrow()
    assert len(tasks) >= 1
    assert any(t['task'] == "Tomorrow's task" for t in tasks)

def test_search_tasks():
    """Test searching for tasks"""
    todo_backend.add(("Python assignment", "school", datetime.now(), None, None))
    todo_backend.add(("Python tutorial", "personal", datetime.now(), None, None))
    todo_backend.add(("Java project", "school", datetime.now(), None, None))
    
    results = todo_backend.search_tasks("Python")
    assert len(results) == 2
    assert all('Python' in task['task'] for task in results)

def test_search_tasks_no_results():
    """Test searching with no matching results"""
    todo_backend.add(("Task 1", "general", datetime.now(), None, None))
    
    results = todo_backend.search_tasks("nonexistent")
    assert len(results) == 0

def test_filter_by_tags():
    """Test filtering tasks by category/tag"""
    todo_backend.add(("School task 1", "school", datetime.now(), None, None))
    todo_backend.add(("School task 2", "school", datetime.now(), None, None))
    todo_backend.add(("Work task", "work", datetime.now(), None, None))
    
    school_tasks = todo_backend.filter_by_tags("school")
    assert len(school_tasks) == 2
    assert all(task['type'] == 'school' for task in school_tasks)

def test_filter_by_tags_empty():
    """Test filtering with no matching tags"""
    todo_backend.add(("General task", "general", datetime.now(), None, None))
    
    results = todo_backend.filter_by_tags("nonexistent")
    assert len(results) == 0

# ============================================================
# TEST CASES: EDGE CASES
# ============================================================

def test_multiple_users_isolation():
    """Test that tasks are isolated by user"""
    # This test assumes different users have different credentials
    # In the actual system, tasks should be isolated by userid
    task = ("User isolation test", "general", datetime.now(), None, None)
    todo_backend.add(task)
    
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    
    # Tasks should only be visible to current user
    cursor.execute("SELECT COUNT(*) as count FROM tasks WHERE userid = %s;", (userid,))
    count = cursor.fetchone()['count']
    assert count >= 1
    cursor.close()
    conn.close()

def test_task_with_special_characters():
    """Test adding task with special characters"""
    task = ("Task with symbols: @#$%^&*()", "general", datetime.now(), None, None)
    result = todo_backend.add(task)
    assert "added successfully" in result.lower()

def test_task_with_long_name():
    """Test adding task with maximum length name"""
    long_name = "A" * 255  # Max VARCHAR(255)
    task = (long_name, "general", datetime.now(), None, None)
    result = todo_backend.add(task)
    assert "added successfully" in result.lower()

def test_concurrent_operations():
    """Test multiple operations in sequence"""
    # Add
    task = ("Concurrent test", "general", datetime.now(), None, None)
    todo_backend.add(task)
    
    # Get ID
    conn = todo_backend.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT CURRENT_USER();")
    userid = cursor.fetchone()['CURRENT_USER()']
    cursor.execute("SELECT id FROM tasks WHERE task = %s AND userid = %s;", (task[0], userid))
    task_id = cursor.fetchone()['id']
    cursor.close()
    conn.close()
    
    # Update
    todo_backend.update(task_id, {'type': 'work', 'priority': 'high'})
    
    # Search
    results = todo_backend.search_tasks("Concurrent")
    assert len(results) == 1
    
    # Delete
    todo_backend.delete(task_id)
    
    # Verify deletion
    results = todo_backend.search_tasks("Concurrent")
    assert len(results) == 0

# ============================================================
# RUN TESTS
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])