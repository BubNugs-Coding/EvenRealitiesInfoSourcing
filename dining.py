"""
FlikIS dining hall menu scraper.
Fetches today's lunch and dinner menus from Pomfret School's FlikIS dining API.
"""

from datetime import date
from typing import Tuple
import requests

# Hardcoded API endpoints
API_BASE_URL = "https://pomfretschool.api.flikisdining.com"
SCHOOL_ID = 7144
SCHOOL_SLUG = "pomfret-school-main-house"
MENU_TYPE_IDS = {
    "lunch": 2776,
    "dinner": 3340
}


def get_today_lunch_and_dinner() -> Tuple[list[str], list[str]]:
    """
    Fetch today's lunch and dinner menus from FlikIS API.
    
    Returns:
        Tuple of (lunch_items, dinner_items), each is a list of food item names as strings.
    """
    today = date.today()
    year = today.year
    month = today.month
    day = today.day
    
    lunch_items = _fetch_menu_items_from_api("lunch", year, month, day)
    dinner_items = _fetch_menu_items_from_api("dinner", year, month, day)
    
    return (lunch_items, dinner_items)


def _fetch_menu_items_from_api(menu_type: str, year: int, month: int, day: int) -> list[str]:
    """
    Fetch menu items from FlikIS API full menu endpoint.
    
    Args:
        menu_type: "lunch" or "dinner"
        year: Year (e.g., 2025)
        month: Month (1-12)
        day: Day (1-31)
        
    Returns:
        List of food item names as strings
    """
    try:
        menu_type_id = MENU_TYPE_IDS.get(menu_type)
        if not menu_type_id:
            return []
        
        # Use the full menu endpoint which returns week data
        url = f"{API_BASE_URL}/menu/api/weeks/school/{SCHOOL_ID}/menu-type/{menu_type_id}/{year}/{month}/{day}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        days = data.get("days", [])
        
        # Find the menu for the specific date
        target_date = f"{year}-{month:02d}-{day:02d}"
        target_day = next((d for d in days if d.get("date") == target_date), None)
        
        if not target_day:
            return []
        
        menu_items = target_day.get("menu_items", [])
        items = []
        
        for item in menu_items:
            # Skip section titles and station headers
            if item.get("is_section_title") or item.get("is_station_header") or item.get("is_holiday"):
                continue
            
            # Skip blank lines
            if item.get("blank_line"):
                continue
            
            # Extract food name from text field or food object
            text = item.get("text", "").strip()
            food = item.get("food")
            
            if food:
                # If there's a food object, get the name from it
                food_name = food.get("name") or food.get("item_name")
                if food_name:
                    items.append(food_name.strip())
            elif text and not item.get("is_section_title"):
                # Use text field if it's not a section title
                items.append(text)
        
        return items
    except requests.RequestException as e:
        print(f"Error fetching {menu_type} menu from API: {e}")
        return []
    except Exception as e:
        print(f"Error parsing {menu_type} menu from API: {e}")
        return []

