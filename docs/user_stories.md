# **User Stories — To-Do Web Application (Team 5)**

This document describes the consolidated, detailed user stories that define the functional and non-functional requirements of the To-Do Web Application.
Stories follow the standard format:

**As a <user>, I want <goal> so that <benefit>.**

---

## **1. Core Task Management Stories (CRUD + Date-Based Views)**

### **US-01 — Create, Edit, View, and Delete My Tasks**

As a **user**, I want to **add new tasks, view my task list, update existing tasks, and delete tasks**,
so that **I can manage everything I need to do in a clean and organized way**.

### **US-02 — View Important Tasks Based on Date (Next, Today, Tomorrow)**

As a **user**, I want to **quickly see tasks that are upcoming, due today, or due tomorrow**,
so that **I can focus on what needs immediate attention and plan for what’s next**.

---

## **2. Enhanced Organization Stories (Priority, Tags, Search)**

### **US-03 — Prioritize My Tasks**

As a **user**, I want to **assign priorities (high, medium, low)** to my tasks,
so that **I can clearly see which tasks matter most and organize my time effectively**.

### **US-04 — Filter My Tasks Using Tags**

As a **user**, I want to **add tags to my tasks and filter tasks by specific tags**,
so that **I can group tasks by categories (school, work, errands, etc.) and find them easily**.

### **US-05 — Search for Tasks by Keyword**

As a **user**, I want to **search for tasks using a keyword**,
so that **I can instantly locate specific tasks without scrolling through my full list**.

---

## **3. Web Interface Stories (Frontend UI)**

### **US-06 — Interact With My Tasks Through a Clean Web Interface**

As a **user**, I want a **simple and intuitive webpage** where I can view, create, update, delete, search, and filter my tasks,
so that **I can manage everything visually and easily without needing technical knowledge**.

### **US-07 — Edit Tasks Through an On-Page Form**

As a **user**, I want to **click a task to update any of its fields (text, priority, tags, dates, status)**,
so that **modifying my tasks is fast and requires minimal steps**.

---

## **4. Backend & API Stories (Developer-Facing)**

### **US-08 — Access a Reliable REST API for All Task Operations**

As a **developer**, I want a **structured REST backend (Flask + MySQL)** with routes for CRUD operations, search, tags, and priority,
so that **the frontend can communicate with the backend cleanly and data is always consistent**.

### **US-09 — Receive Clear Errors and Validation From the API**

As a **developer**, I want the backend to **validate inputs and return helpful error messages**,
so that **the frontend can show correct feedback and prevent bugs or invalid operations**.

---

## **5. Testing, Logging, Documentation Stories (Developer + Instructor)**

### **US-10 — Have Automated Unit Tests and Integration Tests**

As a **developer**, I want **unit tests for all backend functions and integration tests for full frontend-to-backend flows**,
so that **the application remains stable, and I can trust that new changes won’t break existing features**.

### **US-11 — Maintain Logs and Generate Reports**

As a **developer**, I want the backend to **log errors and API actions** and generate **coverage + test reports**,
so that **I can diagnose issues efficiently and meet course deliverables**.

### **US-12 — Provide a Clear User Manual and Project Documentation**

As a **new user or instructor**, I want **easy-to-read documentation** (user manual, use cases, sprint retrospectives, design documents),
so that **I can understand how to use, evaluate, or build on the system**.

---