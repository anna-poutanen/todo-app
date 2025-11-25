from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from datetime import datetime
import logging
import todo_backend

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Helper function to parse datetime strings
def parse_datetime(date_str):
    """Parse datetime string or return None"""
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except (ValueError, AttributeError):
        return None

# ------------------------------------------------------------
# ROUTES
# ------------------------------------------------------------

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks for the current user"""
    try:
        conn = todo_backend.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT CURRENT_USER();")
        userid = cursor.fetchone()['CURRENT_USER()']
        
        cursor.execute("""
            SELECT id, task, type, started, due_date, done, status, priority, tags, created_at
            FROM tasks
            WHERE userid = %s
            ORDER BY FIELD(priority, 'high', 'medium', 'low'), 
                     due_date IS NULL, due_date ASC, created_at ASC;
        """, (userid,))
        
        tasks = cursor.fetchall()
        
        # Convert datetime objects to strings
        for task in tasks:
            for key, value in task.items():
                if isinstance(value, datetime):
                    task[key] = value.isoformat()
        
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'tasks': tasks})
    
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks', methods=['POST'])
def add_task():
    """Add a new task"""
    try:
        data = request.json
        task_name = data.get('task', '').strip()
        task_type = data.get('type', 'general')
        priority = data.get('priority', 'medium')
        started = parse_datetime(data.get('started'))
        due_date = parse_datetime(data.get('due_date'))
        done = parse_datetime(data.get('done'))
        
        if not task_name:
            return jsonify({'success': False, 'error': 'Task name is required'}), 400
        
        task = (task_name, task_type, started, due_date, done)
        result = todo_backend.add(task)
        
        # Get the task ID that was just created and set priority
        conn = todo_backend.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT CURRENT_USER();")
        userid = cursor.fetchone()['CURRENT_USER()']
        
        cursor.execute("SELECT id FROM tasks WHERE task=%s AND userid=%s ORDER BY created_at DESC LIMIT 1;", 
                      (task_name, userid))
        task_result = cursor.fetchone()
        
        if task_result:
            task_id = task_result['id']
            # Set the priority for the new task
            try:
                todo_backend.set_priority(task_id, priority)
            except:
                pass  # Priority setting failed but task was created
        
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'message': result})
    
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error adding task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Update an existing task"""
    try:
        data = request.json
        
        # Get the task name from the database using task_id
        conn = todo_backend.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT CURRENT_USER();")
        userid = cursor.fetchone()['CURRENT_USER()']
        
        cursor.execute("SELECT task FROM tasks WHERE id = %s AND userid = %s", (task_id, userid))
        result = cursor.fetchone()
        
        if not result:
            cursor.close()
            conn.close()
            return jsonify({'success': False, 'error': 'Task not found'}), 404
        
        task_name = result['task']
        
        # Build the update
        task_type = data.get('type', 'general')
        due_date = parse_datetime(data.get('due_date'))
        priority = data.get('priority', 'medium')
        status = data.get('status', 'pending')
        
        # Update the task fields
        if status == 'completed':
            done = datetime.now()
        else:
            done = None
        
        cursor.execute("""
            UPDATE tasks
            SET type=%s, due_date=%s, done=%s, status=%s, priority=%s
            WHERE id=%s AND userid=%s;
        """, (task_type, due_date, done, status, priority, task_id, userid))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'message': f'Task "{task_name}" updated successfully!'})
    
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error updating task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    try:
        result = todo_backend.delete(task_id)
        return jsonify({'success': True, 'message': result})
    
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 404
    except Exception as e:
        logger.error(f"Error deleting task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>/priority', methods=['PUT'])
def update_priority(task_id):
    """Update task priority"""
    try:
        data = request.json
        priority = data.get('priority', 'medium')
        
        todo_backend.set_priority(task_id, priority)
        return jsonify({'success': True, 'message': 'Priority updated successfully'})
    
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error updating priority: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/next', methods=['GET'])
def get_next_task():
    """Get the next pending task"""
    try:
        task = todo_backend.next_task()
        if task:
            # Convert tuple to dictionary
            task_dict = {
                'id': task[0],
                'task': task[1],
                'type': task[2],
                'started': task[3].isoformat() if task[3] else None,
                'due_date': task[4].isoformat() if task[4] else None,
                'done': task[5].isoformat() if task[5] else None,
                'status': task[6],
                'userid': task[7]
            }
            return jsonify({'success': True, 'task': task_dict})
        else:
            return jsonify({'success': True, 'task': None, 'message': 'No pending tasks'})
    
    except Exception as e:
        logger.error(f"Error getting next task: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/today', methods=['GET'])
def get_today_tasks():
    """Get tasks due today"""
    try:
        tasks = todo_backend.today()
        for task in tasks:
            for key, value in task.items():
                if isinstance(value, datetime):
                    task[key] = value.isoformat()
        return jsonify({'success': True, 'tasks': tasks})
    except Exception as e:
        logger.error(f"Error getting today's tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/tomorrow', methods=['GET'])
def get_tomorrow_tasks():
    """Get tasks due tomorrow"""
    try:
        tasks = todo_backend.tomorrow()
        for task in tasks:
            for key, value in task.items():
                if isinstance(value, datetime):
                    task[key] = value.isoformat()
        return jsonify({'success': True, 'tasks': tasks})
    except Exception as e:
        logger.error(f"Error getting tomorrow's tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/search', methods=['GET'])
def search_tasks():
    """Search tasks by query"""
    try:
        query = request.args.get('q', '').strip()
        if not query:
            return jsonify({'success': False, 'error': 'Search query is required'}), 400
        
        tasks = todo_backend.search_tasks(query)
        
        # Convert datetime objects to strings
        for task in tasks:
            for key, value in task.items():
                if isinstance(value, datetime):
                    task[key] = value.isoformat()
        
        return jsonify({'success': True, 'tasks': tasks})
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error searching tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/tasks/filter/<tag>', methods=['GET'])
def filter_tasks(tag):
    """Filter tasks by tag"""
    try:
        tasks = todo_backend.filter_by_tags(tag)
        
        # Convert datetime objects to strings
        for task in tasks:
            for key, value in task.items():
                if isinstance(value, datetime):
                    task[key] = value.isoformat()
        
        return jsonify({'success': True, 'tasks': tasks})
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error filtering tasks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)