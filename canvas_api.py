"""
Canvas To-Do API client.
Fetches assignments due in the next N days from Canvas LMS.
"""

from datetime import datetime, timedelta, timezone
import requests

# Hardcoded Canvas API credentials
CANVAS_BASE_URL = "https://pomfret.instructure.com"
CANVAS_TOKEN = "22006~QLcyUGEtGJ4nuuG3CFUfNNaXyhWUkxFZ96QD8NcQEVYfaE2FeU4MVhhceKU3rF4G"


def get_assignments_due_in_next_days(days: int = 7) -> list[dict]:
    """
    Fetch assignments due within the next N days from Canvas To-Do API.
    
    Args:
        days: Number of days to look ahead (default: 7)
        
    Returns:
        List of assignment dicts, each containing:
        {
            "name": str,        # assignment name
            "course_id": int,   # course ID (or None)
            "due_at": datetime, # timezone-aware UTC datetime
        }
        Sorted by due_at ascending.
    """
    # Remove trailing slash if present
    base_url = CANVAS_BASE_URL.rstrip("/")
    
    headers = {
        "Authorization": f"Bearer {CANVAS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    assignments = []
    url = f"{base_url}/api/v1/users/self/todo"
    now = datetime.now(timezone.utc)
    cutoff = now + timedelta(days=days)
    
    while url:
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            for item in data:
                # Only process items of type "submitting" that have an assignment
                if item.get("type") == "submitting" and item.get("assignment"):
                    assignment = item["assignment"]
                    due_at_str = assignment.get("due_at")
                    
                    if not due_at_str:
                        continue
                    
                    # Parse ISO 8601 datetime string (e.g., "2024-12-04T23:59:00Z")
                    try:
                        due_at = datetime.fromisoformat(due_at_str.replace("Z", "+00:00"))
                        if not due_at.tzinfo:
                            due_at = due_at.replace(tzinfo=timezone.utc)
                    except ValueError:
                        continue
                    
                    # Filter to items within the date range
                    if now <= due_at <= cutoff:
                        assignments.append({
                            "name": assignment.get("name", "Unnamed Assignment"),
                            "course_id": assignment.get("course_id"),
                            "due_at": due_at
                        })
            
            # Handle pagination
            links = response.links
            url = links.get("next", {}).get("url") if links else None
            
        except requests.RequestException as e:
            print(f"Error fetching Canvas To-Do: {e}")
            break
        except Exception as e:
            print(f"Error processing Canvas To-Do response: {e}")
            break
    
    # Sort by due date ascending
    assignments.sort(key=lambda x: x["due_at"])
    
    return assignments



