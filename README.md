--> Food Ordering System with AI-Powered Menu Search

--> Project Overview

The Food Ordering System with AI-Powered Menu Search is a full-stack web application that enables customers to browse restaurant menus, search for dishes using natural language, place orders, and track order status. The system also provides an Admin Dashboard to manage menu items, process customer orders, update order status, and monitor restaurant analytics. The application is developed using a client-server architecture with React.js, FastAPI, SQLAlchemy ORM, and SQLite.

---

--> Tech Stack Used

--> Frontend
- React.js
- Vite
- JavaScript (ES6)
- CSS3

--> Backend
- Python 3
- FastAPI
- SQLAlchemy ORM
- Uvicorn

--> Database
- SQLite

--> AI Search
- Rule-Based Hybrid Search
- Regular Expressions (Regex)
- Keyword Matching
- Relevance Scoring

--> Development Tools
- Visual Studio Code / Antigravity IDE
- Git & GitHub
- npm
- Python Virtual Environment (venv)

---

--> Architecture Decisions

- Adopted a Client-Server Architecture to separate the frontend, backend, and database for better scalability and maintainability.
- Used React.js to build a responsive and interactive user interface for both Customer and Admin modules.
- Chose FastAPI to develop high-performance RESTful APIs with efficient request handling.
- Used SQLAlchemy ORM to simplify database operations and improve code maintainability.
- Selected SQLite as a lightweight relational database suitable for development and project deployment.
- Implemented a Rule-Based AI Search Engine to process natural language queries by analyzing price constraints, dietary preferences, negations, and keywords without relying on external AI services.

---

--> Setup Instructions

-->Backend

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment (Windows):

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the backend server:

```bash
python -m uvicorn main:app --reload
```

Backend URL:

```
http://127.0.0.1:8000
```

--> Frontend

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Run the frontend:

```bash
npm run dev
```

Frontend URL:

```
http://localhost:5173
```

---

-->Assumptions Made

- The application is designed for a single restaurant.
- Customers can browse the menu, search dishes, place orders, and track their orders without authentication.
- Only the Admin can manage menu items and update order status.
- Only available menu items are displayed to customers.
- The AI search returns recommendations based on the current menu stored in the database.
- Order status follows the predefined workflow:
  **Placed → Confirmed → Preparing → Ready → Picked Up**.
