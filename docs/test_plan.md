# Test Plan - Todo Application

## Project Information
- **Project Name:** Todo Manager Application
- **Version:** 1.0
- **Date:** 2025-01-18

## 1. Introduction

### 1.1 Purpose
This document outlines the testing strategy for the Todo Manager application, including unit tests for the backend functionality and integration tests for the full application stack.

### 1.2 Scope
Testing covers:
- Backend database operations (todo_backend.py)
- API endpoints (app.py)
- Data validation and error handling
- User isolation and data integrity
- Edge cases and boundary conditions

### 1.3 Test Environment
- **Database:** MySQL (SE101_Team_05)
- **Backend:** Python 3.x with Flask
- **Testing Framework:** pytest
- **Coverage Tool:** coverage.py

## 2. Test Strategy

### 2.1 Test Levels

#### Unit Tests
- Individual function testing
- Backend logic validation
- Database operations
- Error handling

#### Integration Tests
- API endpoint testing
- Frontend-backend communication
- End-to-end workflows

### 2.2 Test Types

#### Functional Testing
- Verify all features work as specified
- Test CRUD operations
- Validate search and filter functionality

#### Negative Testing
- Test invalid inputs
- Test boundary conditions
- Test error handling

#### Performance Testing
- Test response times
- Test concurrent operations
- Test database query efficiency

## 3. Test Cases

### 3.1 Add Task Functionality

| Test ID | Test Case | Input | Expected Output | Priority |
|---------|-----------|-------|-----------------|----------|
| TC-ADD-001 | Add new task successfully | Valid task tuple | Success message, task in DB | High |
| TC-ADD-002 | Add duplicate task | Existing task | ValueError/RuntimeError | High |
| TC-ADD-003 | Add empty task | Empty string | ValueError | High |
| TC-ADD-004 | Add task with all fields | Complete task data | Success with all fields saved | Medium |
| TC-ADD-005 | Add task with invalid type | String instead of tuple | TypeError/ValueError | Medium |
| TC-ADD-006 | Add task with special characters | Task with @#$%^&*() | Success | Low |
| TC-ADD-007 | Add task with maximum length | 255 character name | Success | Low |

### 3.2 Update Task Functionality

| Test ID | Test Case | Input | Expected Output | Priority |
|---------|-----------|-------|-----------------|----------|
| TC-UPD-001 | Update existing task | Valid task ID + data | Success message | High |
| TC-UPD-002 | Update nonexistent task | Invalid task ID | ValueError | High |
| TC-UPD-003 | Update with invalid ID | Negative/zero ID | ValueError | High |
| TC-UPD-004 | Mark task as complete | Task ID + completion data | Status=completed, done timestamp | High |
| TC-UPD-005 | Update task priority | Task ID + priority | Priority updated | Medium |
| TC-UPD-006 | Update task type | Task ID + new type | Type updated | Medium |

### 3.3 Delete Task Functionality

| Test ID | Test Case | Input | Expected Output | Priority |
|---------|-----------|-------|-----------------|----------|
| TC-DEL-001 | Delete existing task | Valid task ID | Success message, task removed | High |
| TC-DEL-002 | Delete nonexistent task | Invalid task ID | ValueError | High |
| TC-DEL-003 | Delete with invalid ID | Negative/zero ID | ValueError | High |

### 3.4 Priority Management

| Test ID | Test Case | Input | Expected Output | Priority |
|---------|-----------|-------|-----------------|----------|
| TC-PRI-001 | Set priority to high | Task ID + 'high' | Priority = high | High |
| TC-PRI-002 | Set priority to medium | Task ID + 'medium' | Priority = medium | High |
| TC-PRI-003 | Set priority to low | Task ID + 'low' | Priority = low | High |
| TC-PRI-004 | Set invalid priority | Task ID + invalid value | ValueError | Medium |

### 3.5 Query Functionality

| Test ID | Test Case | Input | Expected Output | Priority |
|---------|-----------|-------|-----------------|----------|
| TC-QRY-001 | Get next pending task | None | Next task or None | High |
| TC-QRY-002 | Get next task (empty DB) | None | None | Medium |
| TC-QRY-003 | Get today's tasks | None | List of tasks due today | High |
| TC-QRY-004 | Get tomorrow's tasks | None | List of tasks due tomorrow | High |
| TC-QRY-005 | Search tasks by keyword | Search string | Matching tasks | High |
| TC-QRY-006 | Search with no results | Non-matching string | Empty list | Medium |
| TC-QRY-007 | Filter by category | Category name | Tasks in that category | High |
| TC-QRY-008 | Filter with no results | Non-existent category | Empty list | Medium |

### 3.6 Edge Cases

| Test ID | Test Case | Input | Expected Output | Priority |
|---------|-----------|-------|-----------------|----------|
| TC-EDG-001 | User isolation | Multiple users | Each sees only their tasks | High |
| TC-EDG-002 | Concurrent operations | Multiple ops in sequence | All succeed | Medium |
| TC-EDG-003 | Database connection failure | Disconnect DB | Graceful error handling | High |

## 4. Test Data

### 4.1 Valid Test Data
```python
valid_task = ("Complete documentation", "work", datetime.now(), None, None)
valid_priorities = ['high', 'medium', 'low']
valid_types = ['general', 'school', 'work', 'personal', 'shopping']
```

### 4.2 Invalid Test Data
```python
empty_task = ("", "general", None, None, None)
invalid_priority = "urgent"
invalid_id = -1
duplicate_task = (existing_task_name, "general", datetime.now(), None, None)
```

## 5. Test Execution

### 5.1 Prerequisites
- Python 3.7+ installed
- MySQL database accessible
- pytest and coverage packages installed
- Test user credentials configured

### 5.2 Running Tests

**Run all tests:**
```bash
pytest tests/test_todo_backend.py -v
```

**Run with coverage:**
```bash
coverage run -m pytest tests/test_todo_backend.py -v
coverage report -m
```

**Run specific test:**
```bash
pytest tests/test_todo_backend.py::test_add_new_task -v
```

### 5.3 Test Schedule
- Run tests before each commit
- Full test suite before merge requests
- Coverage analysis weekly
- Regression testing after bug fixes

## 6. Success Criteria

### 6.1 Coverage Goals
- **Minimum:** 70% code coverage
- **Target:** 85% code coverage
- **Critical functions:** 100% coverage

### 6.2 Pass Criteria
- All high-priority tests must pass
- 95% of medium-priority tests must pass
- No critical bugs remain unfixed
- All edge cases handled gracefully

## 7. Risks and Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Database connection failures | High | Implement connection retry logic |
| Test data pollution | Medium | Clean up after each test |
| Concurrent access issues | Medium | Test multi-user scenarios |
| Performance degradation | Low | Monitor query execution times |

## 8. Test Deliverables

1. Test suite (test_todo_backend.py)
2. Test plan (this document)
3. Test report (test_report.md)
4. Coverage reports (HTML and console)
5. Bug reports (if any)
