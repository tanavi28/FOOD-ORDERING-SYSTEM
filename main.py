import datetime
# pyrefly: ignore [missing-import]
from fastapi import FastAPI, Depends, HTTPException, Query, status
# pyrefly: ignore [missing-import]
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
# pyrefly: ignore [missing-import]
from sqlalchemy import func
from typing import List

from database import engine, Base, get_db
from models import MenuItem, Order, OrderItem
from schemas import (
    MenuItemCreate, MenuItemResponse,
    OrderCreate, OrderResponse, OrderStatusUpdate,
    DashboardResponse, PopularItem, OrderStatusCount
)
from search import search_menu

# Tables initialization in SQLite
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Food Ordering System with AI-Search API")

# Setup CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SEED DATA LIST
SEED_MENU_ITEMS = [
    {
        "name": "Spicy Peri-Peri Paneer Tikka",
        "description": "Succulent paneer cubes marinated in a fiery peri-peri spice blend and grilled to perfection. Very spicy and hot.",
        "category": "Starters",
        "price": 180.0,
        "is_vegetarian": True,
        "is_non_vegetarian": False,
        "is_spicy": True,
        "is_available": True
    },
    {
        "name": "Classic Butter Chicken",
        "description": "Tender chicken pieces simmered in a rich, buttery, and creamy tomato gravy. Mildly sweet.",
        "category": "Mains",
        "price": 320.0,
        "is_vegetarian": False,
        "is_non_vegetarian": True,
        "is_spicy": False,
        "is_available": True
    },
    {
        "name": "Spicy Chicken Wings",
        "description": "Crispy fried chicken wings tossed in extra hot buffalo pepper sauce. Extremely spicy and crispy.",
        "category": "Starters",
        "price": 240.0,
        "is_vegetarian": False,
        "is_non_vegetarian": True,
        "is_spicy": True,
        "is_available": True
    },
    {
        "name": "Vegetarian Garlic Hakka Noodles",
        "description": "Stir-fried noodles with garlic, fresh vegetables like capsicum, cabbage, and flavorful light sauces. Non-fried, healthy lunch option.",
        "category": "Mains",
        "price": 150.0,
        "is_vegetarian": True,
        "is_non_vegetarian": False,
        "is_spicy": False,
        "is_available": True
    },
    {
        "name": "Spicy Veg Biryani",
        "description": "Long-grain basmati rice cooked with fresh seasonal vegetables and aromatic spices. Served with raita. Spicy food lover's choice.",
        "category": "Mains",
        "price": 190.0,
        "is_vegetarian": True,
        "is_non_vegetarian": False,
        "is_spicy": True,
        "is_available": True
    },
    {
        "name": "Decadent Chocolate Fudge Cake",
        "description": "A slice of rich chocolate fudge cake served warm with chocolate sauce.",
        "category": "Desserts",
        "price": 120.0,
        "is_vegetarian": True,
        "is_non_vegetarian": False,
        "is_spicy": False,
        "is_available": True
    },
    {
        "name": "Fresh Lime Soda",
        "description": "Chilled sparkling lime juice soda, available sweet, salted, or mixed.",
        "category": "Beverages",
        "price": 60.0,
        "is_vegetarian": True,
        "is_non_vegetarian": False,
        "is_spicy": False,
        "is_available": True
    },
    {
        "name": "Steamed Chicken Momos",
        "description": "Steamed dumplings stuffed with minced spiced chicken, served with a fiery tomato dipping sauce. Non-fried, light starter.",
        "category": "Starters",
        "price": 160.0,
        "is_vegetarian": False,
        "is_non_vegetarian": True,
        "is_spicy": False,
        "is_available": True
    },
    {
        "name": "Grilled Fish Fillet",
        "description": "Fresh fish marinated in lemon herb sauce and lightly grilled. Serve with steamed veggies. Zero oil, healthy non-fried lunch.",
        "category": "Mains",
        "price": 280.0,
        "is_vegetarian": False,
        "is_non_vegetarian": True,
        "is_spicy": False,
        "is_available": True
    }
]

# --- MENU API ENDPOINTS ---

@app.post("/api/menu/seed", status_code=status.HTTP_201_CREATED)
def seed_menu(db: Session = Depends(get_db)):
    """Seeds the database with default items if it's empty."""
    item_count = db.query(MenuItem).count()
    if item_count > 0:
        return {"message": f"Database already has {item_count} items. Seeding skipped."}
    
    for item_data in SEED_MENU_ITEMS:
        item = MenuItem(**item_data)
        db.add(item)
    db.commit()
    return {"message": f"Successfully seeded {len(SEED_MENU_ITEMS)} menu items."}

@app.get("/api/menu", response_model=List[MenuItemResponse])
def get_menu(admin: bool = False, db: Session = Depends(get_db)):
    """
    Returns the list of menu items.
    For customers (admin=False), returns only available items.
    For admin (admin=True), returns all items.
    """
    query = db.query(MenuItem)
    if not admin:
        query = query.filter(MenuItem.is_available == True)
    return query.all()

@app.get("/api/menu/search")
def search_menu_endpoint(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    """
    NLP powered AI search. Returns items ranked by query match.
    """
    all_items = db.query(MenuItem).all()
    results = search_menu(all_items, q)
    
    response_data = []
    for r in results:
        item = r["item"]
        response_data.append({
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "category": item.category,
            "price": item.price,
            "is_vegetarian": item.is_vegetarian,
            "is_non_vegetarian": item.is_non_vegetarian,
            "is_spicy": item.is_spicy,
            "is_available": item.is_available,
            "score": round(r["score"], 2)
        })
    return response_data

@app.get("/api/menu/{item_id}", response_model=MenuItemResponse)
def get_menu_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item


@app.post("/api/menu", response_model=MenuItemResponse, status_code=status.HTTP_201_CREATED)
def create_menu_item(item: MenuItemCreate, db: Session = Depends(get_db)):
    db_item = MenuItem(
        name=item.name,
        description=item.description,
        category=item.category,
        price=item.price,
        is_vegetarian=item.is_vegetarian,
        is_non_vegetarian=item.is_non_vegetarian,
        is_spicy=item.is_spicy,
        is_available=item.is_available
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@app.put("/api/menu/{item_id}", response_model=MenuItemResponse)
def update_menu_item(item_id: int, updated_item: MenuItemCreate, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    for key, value in updated_item.dict().items():
        setattr(db_item, key, value)
        
    db.commit()
    db.refresh(db_item)
    return db_item

@app.delete("/api/menu/{item_id}", status_code=status.HTTP_200_OK)
def delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    db.delete(db_item)
    db.commit()
    return {"message": "Menu item deleted successfully"}

# --- ORDERS API ENDPOINTS ---

@app.post("/api/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def place_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    if not order_data.items:
        raise HTTPException(status_code=400, detail="Cannot place an order with empty cart")
        
    total_price = 0.0
    items_to_create = []
    
    for req_item in order_data.items:
        menu_item = db.query(MenuItem).filter(MenuItem.id == req_item.menu_item_id).first()
        if not menu_item:
            raise HTTPException(status_code=400, detail=f"Menu item ID {req_item.menu_item_id} not found")
        if not menu_item.is_available:
            raise HTTPException(status_code=400, detail=f"Menu item '{menu_item.name}' is currently unavailable")
        if req_item.quantity <= 0:
            raise HTTPException(status_code=400, detail=f"Quantity for '{menu_item.name}' must be positive")
            
        item_total = menu_item.price * req_item.quantity
        total_price += item_total
        
        items_to_create.append(
            OrderItem(
                menu_item_id=menu_item.id,
                quantity=req_item.quantity,
                price_at_order=menu_item.price
            )
        )
        
    db_order = Order(
        status="Placed",
        total_price=rounding(total_price),
        created_at=datetime.datetime.utcnow()
    )
    db.add(db_order)
    db.flush() # Populate db_order.id
    
    for order_item in items_to_create:
        order_item.order_id = db_order.id
        db.add(order_item)
        
    db.commit()
    db.refresh(db_order)
    return db_order

def rounding(value: float) -> float:
    return round(value, 2)

@app.get("/api/orders", response_model=List[OrderResponse])
def get_orders(db: Session = Depends(get_db)):
    """Returns order history, newer first."""
    return db.query(Order).order_by(Order.created_at.desc()).all()

@app.put("/api/orders/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, status_update: OrderStatusUpdate, db: Session = Depends(get_db)):
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
        
    valid_transitions = {
        "Placed": ["Confirmed"],
        "Confirmed": ["Preparing"],
        "Preparing": ["Ready"],
        "Ready": ["Picked Up"],
        "Picked Up": []
    }
    
    current_status = db_order.status
    new_status = status_update.status
    
    if new_status not in ["Placed", "Confirmed", "Preparing", "Ready", "Picked Up"]:
        raise HTTPException(status_code=400, detail=f"Invalid order status value: '{new_status}'")
        
    if new_status not in valid_transitions.get(current_status, []) and new_status != current_status:
        # Prevent jumping status steps, but allow resubmitting the current status safely
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid transition. Cannot change order status from '{current_status}' to '{new_status}'."
        )
        
    db_order.status = new_status
    db.commit()
    db.refresh(db_order)
    return db_order

# --- DASHBOARD STATS API ---

@app.get("/api/dashboard/stats", response_model=DashboardResponse)
def get_dashboard_stats(db: Session = Depends(get_db)):
    # 1. Total revenue for today (using Local time UTC day boundary comparison)
    today = datetime.datetime.utcnow().date()
    today_start = datetime.datetime.combine(today, datetime.time.min)
    
    revenue_result = db.query(func.sum(Order.total_price)).filter(
        Order.created_at >= today_start
    ).scalar()
    total_rev = float(revenue_result) if revenue_result is not None else 0.0
    
    # 2. Orders grouped by status
    status_counts = db.query(
        Order.status, func.count(Order.id)
    ).group_by(Order.status).all()
    
    status_map = {s: 0 for s in ["Placed", "Confirmed", "Preparing", "Ready", "Picked Up"]}
    for status_str, count in status_counts:
        if status_str in status_map:
            status_map[status_str] = count
            
    orders_by_status = [
        OrderStatusCount(status=s, count=c) for s, c in status_map.items()
    ]
    
    # 3. Popular items (based on cumulative quantity ordered)
    popular_query = db.query(
        MenuItem.id, 
        MenuItem.name, 
        func.sum(OrderItem.quantity).label("qty_sum")
    ).join(OrderItem).group_by(MenuItem.id).order_by(func.sum(OrderItem.quantity).desc()).limit(5).all()
    
    popular_items = [
        PopularItem(id=item_id, name=name, order_count=int(qty))
        for item_id, name, qty in popular_query
    ]
    
    return DashboardResponse(
        total_revenue_today=rounding(total_rev),
        popular_items=popular_items,
        orders_by_status=orders_by_status
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
