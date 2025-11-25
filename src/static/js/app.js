// API Base URL
const API_URL = '/api';

// Current view state
let currentView = 'grid';
let allTasksData = [];

// Load tasks on page load
document.addEventListener('DOMContentLoaded', () => {
    loadTasks();
    
    // Add task form submission
    document.getElementById('add-task-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        await addTask();
    });
    
    // Edit task form submission
    document.getElementById('edit-task-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        await updateTask();
    });
    
    // Search on Enter key
    document.getElementById('search-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            searchTasks();
        }
    });
    
    // Clear search on input clear
    document.getElementById('search-input').addEventListener('input', (e) => {
        if (e.target.value === '') {
            loadTasks();
        }
    });
});

// Update statistics
function updateStats(tasks) {
    const total = tasks.length;
    const pending = tasks.filter(t => t.status === 'pending').length;
    const completed = tasks.filter(t => t.status === 'completed').length;
    
    document.getElementById('total-tasks').textContent = total;
    document.getElementById('pending-tasks').textContent = pending;
    document.getElementById('completed-tasks').textContent = completed;
}

// Set active view button
function setActiveViewButton(viewName) {
    document.querySelectorAll('#view-buttons .btn-secondary').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.view === viewName) {
            btn.classList.add('active');
        }
    });
}

// Set active tag button
function setActiveTagButton(tagName) {
    document.querySelectorAll('#tag-buttons .tag-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.tag === tagName) {
            btn.classList.add('active');
        }
    });
}

// Clear active tag buttons
function clearActiveTagButtons() {
    document.querySelectorAll('#tag-buttons .tag-btn').forEach(btn => {
        btn.classList.remove('active');
    });
}

// Toggle view (grid/list)
function toggleView(view) {
    currentView = view;
    const container = document.getElementById('tasks-container');
    const viewButtons = document.querySelectorAll('.view-btn');
    
    viewButtons.forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.view === view) {
            btn.classList.add('active');
        }
    });
    
    if (view === 'list') {
        container.classList.add('list-view');
    } else {
        container.classList.remove('list-view');
    }
}

// Scroll to top (for mobile FAB)
function scrollToTop() {
    document.querySelector('.sidebar-content').scrollTop = 0;
}

// Load all tasks
async function loadTasks() {
    try {
        setActiveViewButton('all');
        clearActiveTagButtons();
        document.getElementById('tasks-title').textContent = 'All Tasks';
        const response = await fetch(`${API_URL}/tasks`);
        const data = await response.json();
        
        if (data.success) {
            allTasksData = data.tasks;
            displayTasks(data.tasks);
            updateStats(data.tasks);
        } else {
            showError('Failed to load tasks: ' + data.error);
        }
    } catch (error) {
        showError('Error loading tasks: ' + error.message);
    }
}

// Display tasks in the grid
function displayTasks(tasks) {
    const container = document.getElementById('tasks-container');
    
    if (!tasks || tasks.length === 0) {
        container.innerHTML = '<p class="no-tasks"><i class="fas fa-inbox"></i><br>No tasks found</p>';
        return;
    }
    
    container.innerHTML = tasks.map(task => `
        <div class="task-card priority-${task.priority || 'medium'} ${task.status === 'completed' ? 'completed' : ''}" onclick="openEditModal(${task.id})">
            <h3 class="task-title">${escapeHtml(task.task)}</h3>
            <div class="task-badges">
                <span class="badge badge-type">${escapeHtml(task.type || 'general')}</span>
                <span class="badge badge-priority ${task.priority || 'medium'}">
                    ${(task.priority || 'medium').toUpperCase()}
                </span>
                <span class="badge badge-status">${escapeHtml(task.status || 'pending')}</span>
            </div>
            
            <div class="task-details">
                ${task.due_date ? `
                    <p><i class="fas fa-calendar"></i> Due: ${formatDate(task.due_date)}</p>
                ` : '<p><i class="fas fa-calendar"></i> No due date</p>'}
                
                ${task.tags ? `
                    <p><i class="fas fa-tags"></i> ${escapeHtml(task.tags)}</p>
                ` : ''}
                
                <p><i class="fas fa-clock"></i> Created: ${formatDate(task.created_at)}</p>
            </div>
            
            <div class="task-actions" onclick="event.stopPropagation()">
                <button onclick="openEditModal(${task.id}); event.stopPropagation();" class="btn btn-edit">
                    <i class="fas fa-edit"></i> Edit
                </button>
                <button onclick="deleteTask(${task.id}); event.stopPropagation();" class="btn btn-danger">
                    <i class="fas fa-trash"></i> Delete
                </button>
            </div>
        </div>
    `).join('');
    
    updateStats(tasks);
}

// Add new task
async function addTask() {
    const taskName = document.getElementById('task-name').value.trim();
    const taskType = document.getElementById('task-type').value;
    const taskPriority = document.getElementById('task-priority').value;
    const taskDue = document.getElementById('task-due').value;
    
    if (!taskName) {
        showError('Please enter a task name');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/tasks`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                task: taskName,
                type: taskType,
                priority: taskPriority,
                due_date: taskDue || null,
                started: new Date().toISOString()
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showSuccess('Task added successfully!');
            document.getElementById('add-task-form').reset();
            loadTasks();
        } else {
            showError('Failed to add task: ' + data.error);
        }
    } catch (error) {
        showError('Error adding task: ' + error.message);
    }
}

// Open edit modal
async function openEditModal(taskId) {
    try {
        const response = await fetch(`${API_URL}/tasks`);
        const data = await response.json();
        
        if (data.success) {
            const task = data.tasks.find(t => t.id === taskId);
            if (task) {
                document.getElementById('edit-task-id').value = task.id;
                document.getElementById('edit-task-name').value = task.task;
                document.getElementById('edit-task-type').value = task.type || 'general';
                document.getElementById('edit-task-priority').value = task.priority || 'medium';
                document.getElementById('edit-task-status').value = task.status || 'pending';
                
                if (task.due_date) {
                    const dueDate = new Date(task.due_date);
                    document.getElementById('edit-task-due').value = 
                        dueDate.toISOString().slice(0, 16);
                }
                
                document.getElementById('edit-modal').style.display = 'block';
            }
        }
    } catch (error) {
        showError('Error loading task: ' + error.message);
    }
}

// Close edit modal
function closeEditModal() {
    document.getElementById('edit-modal').style.display = 'none';
    document.getElementById('edit-task-form').reset();
}

// Update task
async function updateTask() {
    const taskId = document.getElementById('edit-task-id').value;
    const taskType = document.getElementById('edit-task-type').value;
    const taskDue = document.getElementById('edit-task-due').value;
    const taskPriority = document.getElementById('edit-task-priority').value;
    const taskStatus = document.getElementById('edit-task-status').value;
    
    try {
        const updateResponse = await fetch(`${API_URL}/tasks/${taskId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                type: taskType,
                due_date: taskDue || null,
                priority: taskPriority,
                status: taskStatus,
                done: taskStatus === 'completed' ? new Date().toISOString() : null
            })
        });
        
        const updateData = await updateResponse.json();
        
        if (updateData.success) {
            showSuccess('Task updated successfully!');
            closeEditModal();
            loadTasks();
        } else {
            showError('Failed to update task: ' + updateData.error);
        }
    } catch (error) {
        console.error('Update error:', error);
        showError('Error updating task: ' + error.message);
    }
}

// Delete task
async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/tasks/${taskId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (data.success) {
            showSuccess('Task deleted successfully!');
            loadTasks();
        } else {
            showError('Failed to delete task: ' + data.error);
        }
    } catch (error) {
        showError('Error deleting task: ' + error.message);
    }
}

// Get next task
async function getNextTask() {
    try {
        setActiveViewButton('next');
        clearActiveTagButtons();
        document.getElementById('tasks-title').textContent = 'Next Task';
        const response = await fetch(`${API_URL}/tasks/next`);
        const data = await response.json();
        
        if (data.success) {
            if (data.task) {
                displayTasks([data.task]);
            } else {
                document.getElementById('tasks-container').innerHTML = 
                    '<p class="no-tasks"><i class="fas fa-check-circle"></i><br>No pending tasks!</p>';
            }
        } else {
            showError('Failed to get next task: ' + data.error);
        }
    } catch (error) {
        showError('Error getting next task: ' + error.message);
    }
}

// Load today's tasks
async function loadTodayTasks() {
    try {
        setActiveViewButton('today');
        clearActiveTagButtons();
        document.getElementById('tasks-title').textContent = "Today's Tasks";
        const response = await fetch(`${API_URL}/tasks/today`);
        const data = await response.json();
        
        if (data.success) {
            displayTasks(data.tasks);
        } else {
            showError('Failed to load today\'s tasks: ' + data.error);
        }
    } catch (error) {
        showError('Error loading today\'s tasks: ' + error.message);
    }
}

// Load tomorrow's tasks
async function loadTomorrowTasks() {
    try {
        setActiveViewButton('tomorrow');
        clearActiveTagButtons();
        document.getElementById('tasks-title').textContent = "Tomorrow's Tasks";
        const response = await fetch(`${API_URL}/tasks/tomorrow`);
        const data = await response.json();
        
        if (data.success) {
            displayTasks(data.tasks);
        } else {
            showError('Failed to load tomorrow\'s tasks: ' + data.error);
        }
    } catch (error) {
        showError('Error loading tomorrow\'s tasks: ' + error.message);
    }
}

// Search tasks
async function searchTasks() {
    const query = document.getElementById('search-input').value.trim();
    
    if (!query) {
        showError('Please enter a search term');
        return;
    }
    
    try {
        setActiveViewButton(null);
        clearActiveTagButtons();
        document.getElementById('tasks-title').textContent = `Search: "${query}"`;
        const response = await fetch(`${API_URL}/tasks/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();
        
        if (data.success) {
            displayTasks(data.tasks);
        } else {
            showError('Failed to search tasks: ' + data.error);
        }
    } catch (error) {
        showError('Error searching tasks: ' + error.message);
    }
}

// Filter by tag
async function filterByTag(tag) {
    try {
        setActiveViewButton(null);
        setActiveTagButton(tag);
        document.getElementById('tasks-title').textContent = `Category: ${tag.charAt(0).toUpperCase() + tag.slice(1)}`;
        const response = await fetch(`${API_URL}/tasks/filter/${encodeURIComponent(tag)}`);
        const data = await response.json();
        
        if (data.success) {
            displayTasks(data.tasks);
        } else {
            showError('Failed to filter tasks: ' + data.error);
        }
    } catch (error) {
        showError('Error filtering tasks: ' + error.message);
    }
}

// Utility functions
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = date - now;
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 0) {
        return 'Today ' + date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    } else if (diffDays === 1) {
        return 'Tomorrow ' + date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    } else if (diffDays === -1) {
        return 'Yesterday ' + date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    } else if (diffDays < 0) {
        return 'Overdue by ' + Math.abs(diffDays) + ' days';
    }
    
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showError(message) {
    // Simple alert for now - you could make this prettier
    alert('Error: ' + message);
}

function showSuccess(message) {
    // Simple alert for now - you could make this prettier
    alert('Success: ' + message);
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('edit-modal');
    if (event.target === modal) {
        closeEditModal();
    }
}