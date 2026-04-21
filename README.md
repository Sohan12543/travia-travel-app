# ✈️ TRAVIA – Intelligent Travel Guide & Destination Recommendation System

A smart, full-stack travel web application built with Flask that recommends destinations and generates personalized itineraries based on user preferences.

---

## 🌟 Features

- **User Authentication** – Register/login with session management and SQLite storage
- **Smart Recommendations** – Rule-based engine scores destinations by budget, travel type, and interests
- **Day-by-Day Itineraries** – Auto-generated activity plans with timing
- **Expense Tracker** – Add and visualize trip expenses with budget progress bar
- **Offline Mode** – Itineraries saved to localStorage for offline access
- **Interactive Map** – Leaflet.js integration for destination maps
- **Dark/Light Mode** – Theme toggle with localStorage persistence
- **Sidebar with Saved Trips** – Quick access to all saved trips
- **Responsive Design** – Works on mobile, tablet, and desktop

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.x + Flask |
| Database | SQLite3 |
| Templating | Jinja2 |
| Frontend | HTML5 + Bootstrap 5 |
| Styling | Custom CSS (pastel theme) |
| Scripting | jQuery 3.7 |
| Maps | Leaflet.js + OpenStreetMap |
| Fonts | Playfair Display + DM Sans |

---

## 📁 Project Structure

```
travia/
├── app.py                  # Flask app – routes, models, recommendation engine
├── travia.db               # SQLite database (auto-created)
├── requirements.txt        # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css       # Pastel theme, all component styles
│   └── js/
│       └── app.js          # jQuery – validation, AJAX, UI interactions
└── templates/
    ├── base.html           # Base layout with scripts/links
    ├── app_layout.html     # Sidebar + topbar layout for app pages
    ├── login.html          # Sign in page
    ├── register.html       # Create account page
    ├── dashboard.html      # Home dashboard with stats & saved trips
    ├── preferences.html    # Travel preference form
    ├── results.html        # Destination recommendations grid
    └── itinerary.html      # Day-by-day itinerary + expense tracker
```

---

## 🚀 Setup Instructions

### 1. Clone / Extract Project

```bash
cd travia/
```

### 2. Create Virtual Environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

The app will start at **http://localhost:5000**

The SQLite database (`travia.db`) is created automatically on first run.

---

## 🗃 Database Schema

### `users`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| name | TEXT | User's full name |
| email | TEXT UNIQUE | Email address |
| password | TEXT | SHA-256 hash |
| created_at | TEXT | Timestamp |

### `trips`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| user_id | INTEGER FK | References users.id |
| destination | TEXT | Destination name |
| country | TEXT | Country name |
| budget | REAL | Total budget in USD |
| days | INTEGER | Trip duration |
| travel_type | TEXT | solo / couple / family |
| interests | TEXT | JSON array of interests |
| itinerary | TEXT | JSON day-by-day plan |
| created_at | TEXT | Timestamp |

### `expenses`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| trip_id | INTEGER FK | References trips.id |
| user_id | INTEGER FK | References users.id |
| category | TEXT | accommodation/food/etc |
| description | TEXT | Optional note |
| amount | REAL | Amount in USD |
| date | TEXT | Timestamp |

---

## 🧠 Recommendation Engine

The engine uses a **weighted rule-based scoring** system:

```python
score = 0
# Budget fit (up to 30 points)
if budget >= destination.min_budget:
    score += min((budget / min_budget) * 10, 30)

# Travel type match (25 points)
if travel_type in destination.types:
    score += 25

# Interest overlap (15 points per match)
matched = count(interest in destination.interests)
score += matched * 15

# Quality bonus (up to 10 points)
score += (rating - 4.0) * 10
```

Destinations are ranked by score and the top 6 are returned.

---

## 🌐 Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Redirect to login or dashboard |
| `/register` | GET/POST | User registration |
| `/login` | GET/POST | User login |
| `/logout` | GET | Clear session |
| `/dashboard` | GET | Main dashboard |
| `/preferences` | GET/POST | Set travel preferences |
| `/recommend` | GET | View recommendations |
| `/itinerary/<id>` | GET | View destination itinerary |
| `/save_trip` | POST (JSON) | Save trip to DB |
| `/trip/<id>` | GET | View saved trip |
| `/add_expense` | POST (JSON) | Add expense to trip |
| `/delete_trip/<id>` | POST | Delete a saved trip |
| `/api/destinations` | GET | All destinations as JSON |

---

## 🎨 Design System

**Color Palette (CSS Variables):**
- `--sage` – #b5c9b7 (Primary green)
- `--blush` – #e8c4c4 (Accent pink)
- `--sky` – #aac4d8 (Accent blue)
- `--peach` – #e8c9a8 (Warm accent)
- `--lavender` – #c4b5d4 (Purple accent)

**Typography:**
- Display: Playfair Display (serif)
- Body: DM Sans (sans-serif)

---

## 📸 Key Pages

1. **Login/Register** – Full-screen split layout with animated blobs
2. **Dashboard** – Stats cards, quick actions, saved trips grid, featured destinations
3. **Preferences** – Interactive budget slider, travel type selector, interest grid, day stepper
4. **Results** – Filterable destination cards with highlights and budget info
5. **Itinerary** – Hero image, collapsible day cards, map, expense tracker, budget ring

---

## 📱 Offline Mode

Itineraries are saved to `localStorage` under `travia_offline_trips` key when a trip is saved. They can be accessed without an internet connection by viewing the locally cached JSON.

---

## 🔒 Security Notes

- Passwords are hashed with SHA-256 before storage
- Sessions use a server-side secret key
- SQL queries use parameterized statements to prevent injection

---

*Built with ❤️ using Flask + Jinja2 + jQuery*
