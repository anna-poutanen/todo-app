# Todo App

A full-stack web application for managing tasks with MySQL database backend and Flask API. Features include task creation, editing, deletion, priority management, search functionality, and filtering by categories and dates.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [File Structure](#file-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Usage Guide](#usage-guide)
- [Testing](#testing)
- [Development](#development)
- [Troubleshooting](#troubleshooting)

## Overview

This todo application provides a clean, professional interface for task management with MySQL database persistence. Users can create tasks with priorities, due dates, and categories, then filter and search through them efficiently.

## Features

### Core Functionality
- Create new tasks with name, category, priority, and due date
- Edit existing tasks (type, due date, priority, status)
- Delete tasks with confirmation
- Mark tasks as completed or pending
- View all tasks in a card-based grid layout

### Organization & Filtering
- Search tasks by name, type, or tags
- Filter by category (school, work, personal, shopping)
- View tasks due today
- View tasks due tomorrow
- Get next pending task

### Priority Management
- Three priority levels: High, Medium, Low
- Visual indicators using border colors
- Tasks sorted by priority automatically

### User Interface
- Professional black and white design
- Responsive layout (sidebar + main content area)
- Sticky header navigation
- Modal-based task editing
- Mobile-friendly responsive design

## Technology Stack

### Backend
- Python 3.x
- Flask 3.0.0
- MySQL database
- mysql-connector-python 8.2.0

### Frontend
- HTML5
- CSS3
- Vanilla JavaScript (ES6+)
- Font Awesome 6.4.0 for icons

### Development
- Flask debug mode with auto-reload
- pytest for testing

## File Structure

```
Project/
├── build/
├── docs/
├── src/
│   ├── todo_backend.py         # Database operations and business logic
│   ├── app.py                  # Flask API server
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css       # Application styles
│   │   └── js/
│   │       └── app.js          # Frontend JavaScript
│   └── templates/
│       └── index.html          # Main HTML template
├── tests/
│   └── test_todo_backend.py    # Backend unit tests
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Prerequisites

- Python 3.7 or higher
- MySQL database server
- pip (Python package installer)
- Modern web browser (Chrome, Firefox, Safari, Edge)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Contents of requirements.txt:
```
Flask==3.0.0
flask-cors==4.0.0
mysql-connector-python==8.2.0
```

### 3. Database Setup

Ensure your MySQL server is running and accessible. The application connects to:
- Host: riku.shoshin.uwaterloo.ca
- Database: SE101_Team_05

The database schema includes a tasks table with the following structure:

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task VARCHAR(255) NOT NULL,
    type VARCHAR(50),
    started DATETIME,
    due_date DATETIME,
    done DATETIME,
    status VARCHAR(50),
    userid VARCHAR(255) NOT NULL,
    priority VARCHAR(10) DEFAULT 'medium',
    tags VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(task, userid)
);
```

## Configuration

### Database Connection

Update the database credentials in `src/todo_backend.py`:

```python
def get_connection():
    return mysql.connector.connect(
        host="your-host",
        user="your-username",
        password="your-password",
        database="your-database"
    )
```

### Server Port

The application runs on port 5001 by default. To change it, modify `src/app.py`:

```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
```

## Running the Application

### Start the Flask Server

```bash
cd src
python app.py
```

You should see output similar to:
```
* Running on http://0.0.0.0:5001
* Debug mode: on
```

### Access the Application

Open your web browser and navigate to:
```
http://localhost:5001
```

### Stop the Server

Press `Ctrl + C` in the terminal where the server is running.

## API Documentation

All API endpoints return JSON responses with the following structure:
```json
{
    "success": true/false,
    "data": {},
    "message": "string",
    "error": "string"
}
```

### Endpoints

#### GET /api/tasks
Retrieve all tasks for the current user.

**Response:**
```json
{
    "success": true,
    "
