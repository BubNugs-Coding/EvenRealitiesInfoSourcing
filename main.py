"""
FastAPI backend for Daily QuickList.
Provides a single endpoint that combines dining hall menus and Canvas assignments.
"""

from datetime import date
from fastapi import FastAPI
from dining import get_today_lunch_and_dinner
from canvas_api import get_assignments_due_in_next_days

app = FastAPI()


def build_quicklist_items() -> dict:
    """
    Build the QuickList items combining lunch, dinner, and assignments.
    
    Returns:
        Dict with "date" and "items" keys
    """
    # Format today's date
    today_str = date.today().strftime("%a, %b %d")
    
    # Fetch lunch and dinner menus
    lunch_items, dinner_items = get_today_lunch_and_dinner()
    
    # Fetch assignments due in next 7 days
    try:
        assignments = get_assignments_due_in_next_days(7)
    except Exception as e:
        print(f"Error fetching assignments: {e}")
        assignments = []
    
    # Build items list
    items = []
    
    # Lunch section
    if lunch_items:
        items.append("Lunch:")
        for item in lunch_items[:6]:  # Cap at 6 items for readability
            items.append(f"• {item}")
    else:
        items.append("Lunch: (no data)")
    
    items.append("---")
    
    # Dinner section
    if dinner_items:
        items.append("Dinner:")
        for item in dinner_items[:6]:  # Cap at 6 items for readability
            items.append(f"• {item}")
    else:
        items.append("Dinner: (no data)")
    
    items.append("---")
    
    # Assignments section
    if assignments:
        items.append("This week:")
        for assignment in assignments[:8]:  # Cap at 8 assignments
            # Convert UTC to local timezone
            local_due = assignment["due_at"].astimezone()
            due_str = local_due.strftime("%a %m/%d %I:%M%p")
            items.append(f"{due_str} – {assignment['name']}")
    else:
        items.append("No assignments in next 7 days 🎉")
    
    return {
        "date": today_str,
        "items": items
    }


@app.get("/quicklist/today")
def quicklist_today():
    """
    Main endpoint that returns today's QuickList.
    
    Returns:
        JSON object with "date" and "items" array
    """
    return build_quicklist_items()


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "Daily QuickList Backend"}

