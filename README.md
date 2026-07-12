--> Food Ordering System with AI-Powered Menu Search
 Project Overview

Food Ordering System with AI-Powered Menu Search is a full-stack web application developed using React and FastAPI. It provides separate interfaces for Customers and Admins. Customers can browse menus, search dishes using natural language, place orders, and track their order status. Admins can manage menu items, process orders, and view restaurant analytics.

The project follows a client-server architecture with a React frontend, FastAPI backend, SQLite database, and SQLAlchemy ORM.

---

-->  Features

--> Customer

- Browse menu by category
- View dish details
- AI-powered natural language menu search
- Add items to cart
- Update item quantities
- Place orders
- Track order status in real time

--> Admin

- Add new menu items
- Edit menu items
- Delete menu items
- Toggle item availability
- View incoming orders
- Update order status
- Dashboard analytics
  - Orders by status
  - Popular items
  - Today's revenue

---
--> AI Menu Search

The search engine processes natural language queries such as:

- "Something spicy and vegetarian under 200 rupees"
- "A light lunch that is not fried"

The search engine performs:

- Price extraction using Regular Expressions
- Dietary preference detection
- Negation handling
- Stop-word removal
- Weighted keyword matching
- Relevance ranking

---

--> Tech Stack

--> Frontend

- React
- Vite
- JavaScript
- CSS

--> Backend

- Python
- FastAPI
- SQLAlchemy

--> Database

- SQLite

--> Testing

- verify.py

---

# 📁 Project Structure

food-ordering-ai-search/
│
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── schemas.py
│   ├── search.py
│   ├── verify.py
│   └── restaurant.db
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
└── README.md

---

--> Installation

--> Backend



Navigate to backend

```bash
cd backend
```

Create virtual environment

```bash
python -m venv venv
```

Activate virtual environment

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run backend

```bash
python -m uvicorn main:app --reload
```

Backend runs at

```
http://127.0.0.1:8000
```

---

---> Frontend

Navigate to frontend

```bash
cd frontend
```

Install packages

```bash
npm install
```

Run frontend

```bash
npm run dev
```

Frontend runs at

```
http://localhost:5173
```

---

-->📊 Database

SQLite database is used.

Main tables

- MenuItem
- Order
- OrderItem

---

--> 🔄 Order Workflow

Placed

↓

Confirmed

↓

Preparing

↓

Ready

↓

Picked Up

Invalid state transitions are blocked by the backend.

---

--> Admin Dashboard

Displays

- Today's Revenue
- Orders by Status
- Top 5 Popular Items

---

--> Testing

Run

```bash
python verify.py
```

The test verifies

- Menu retrieval
- AI search
- Order creation
- Status transition validation
- Revenue calculation

---

--> API Endpoints

--> Menu

GET /api/menu

POST /api/menu

PUT /api/menu/{id}

DELETE /api/menu/{id}

---

--> Orders

POST /api/orders

GET /api/orders

PUT /api/orders/{id}/status


--> AI Search

POST /api/search


---> Future Enhancements

- Semantic AI search using Sentence Transformers
- JWT Authentication
- AI-based food recommendations
- Search history
- Voice search
- Personalized recommendations


