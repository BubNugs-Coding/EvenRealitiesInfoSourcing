# Daily QuickList Backend

A small FastAPI backend service that aggregates today's dining hall menus and upcoming Canvas assignments into a single QuickList-style JSON response.

## Features

- **Dining Hall Menus**: Fetches today's lunch and dinner menus from FlikIS API
- **Canvas Assignments**: Fetches assignments due in the next 7 days from Canvas To-Do API
- **Single Endpoint**: Simple `/quicklist/today` endpoint returns everything in one response

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Server

```bash
uvicorn main:app --reload --port 8000
```

The server will be available at `http://localhost:8000`

## API Endpoints

### GET `/quicklist/today`

Returns today's QuickList with lunch, dinner, and assignments.

**Response:**

```json
{
  "date": "Tue, Dec 02",
  "items": [
    "Lunch:",
    "• Herb Roasted Chicken",
    "• Rice Pilaf",
    "• Tomato Basil Soup",
    "---",
    "Dinner:",
    "• Pasta Primavera",
    "• Garlic Bread",
    "• Roasted Veg",
    "---",
    "This week:",
    "Thu 12/04 11:59PM – AP Calc: Derivative Quiz",
    "Fri 12/05 08:00AM – English: Cold War Essay Final",
    "Sun 12/07 03:00PM – Robotics: CAD Check-in"
  ]
}
```

### GET `/`

Health check endpoint.

## Testing

Test the endpoint with curl:

```bash
curl http://localhost:8000/quicklist/today
```

Or visit `http://localhost:8000/docs` for interactive API documentation.

## Project Structure

```
project_root/
├── main.py              # FastAPI app + /quicklist/today endpoint
├── dining.py            # FlikIS API client (hardcoded URLs)
├── canvas_api.py        # Canvas To-Do API client (hardcoded credentials)
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## Configuration

All API credentials and URLs are hardcoded in the source files:
- Canvas API: Configured in `canvas_api.py`
- Dining API: Configured in `dining.py`

## Notes

- Menu items are capped at 6 per meal for readability
- Assignments are capped at 8 items
- Only assignments of type "submitting" are included
- Assignment times are converted from UTC to your local timezone
- The service handles errors gracefully and will show "(no data)" if menus can't be fetched



