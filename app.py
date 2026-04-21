from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import sqlite3
import hashlib
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'travia_secret_key_2024'
DB_PATH = 'travia.db'

# ──────────────────────────────────────────────
# DESTINATION DATA
# ──────────────────────────────────────────────
DESTINATIONS = [
    {
        "id": 1, "name": "Santorini", "country": "Greece",
        "image": "https://images.unsplash.com/photo-1533105079780-92b9be482077?w=600",
        "types": ["couple", "solo"], "interests": ["beach", "history", "food"],
        "budget_range": "high", "min_budget": 2000,
        "description": "Iconic blue domes, volcanic beaches, and breathtaking sunsets over the Aegean Sea.",
        "rating": 4.9, "lat": 36.3932, "lon": 25.4615,
        "highlights": ["Oia Sunset", "Red Beach", "Akrotiri Ruins", "Wine Tasting"],
        "best_time": "Apr–Oct", "currency": "EUR", "language": "Greek"
    },
    {
        "id": 2, "name": "Bali", "country": "Indonesia",
        "image": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=600",
        "types": ["solo", "couple", "family"], "interests": ["beach", "nature", "food", "adventure"],
        "budget_range": "low", "min_budget": 500,
        "description": "Lush rice terraces, ancient temples, vibrant nightlife and world-class surf breaks.",
        "rating": 4.8, "lat": -8.3405, "lon": 115.0920,
        "highlights": ["Ubud Monkey Forest", "Tanah Lot", "Seminyak Beach", "Rice Terraces"],
        "best_time": "Apr–Oct", "currency": "IDR", "language": "Balinese"
    },
    {
        "id": 3, "name": "Kyoto", "country": "Japan",
        "image": "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=600",
        "types": ["solo", "couple", "family"], "interests": ["history", "food", "nature", "culture"],
        "budget_range": "medium", "min_budget": 1200,
        "description": "Ancient temples, geisha districts, bamboo forests and refined Japanese cuisine.",
        "rating": 4.9, "lat": 35.0116, "lon": 135.7681,
        "highlights": ["Fushimi Inari", "Arashiyama Bamboo", "Gion District", "Nishiki Market"],
        "best_time": "Mar–May, Oct–Nov", "currency": "JPY", "language": "Japanese"
    },
    {
        "id": 4, "name": "Patagonia", "country": "Argentina/Chile",
        "image": "https://images.unsplash.com/photo-1531761535209-180857e963b9?w=600",
        "types": ["solo", "couple"], "interests": ["adventure", "nature", "mountains"],
        "budget_range": "high", "min_budget": 2500,
        "description": "Dramatic glaciers, jagged peaks, and untamed wilderness at the end of the world.",
        "rating": 4.8, "lat": -51.6230, "lon": -69.2168,
        "highlights": ["Torres del Paine", "Perito Moreno Glacier", "Los Glaciares NP", "Tierra del Fuego"],
        "best_time": "Nov–Mar", "currency": "ARS/CLP", "language": "Spanish"
    },
    {
        "id": 5, "name": "Amalfi Coast", "country": "Italy",
        "image": "https://images.unsplash.com/photo-1534445867742-43195f401b6c?w=600",
        "types": ["couple", "family"], "interests": ["beach", "food", "history", "nature"],
        "budget_range": "high", "min_budget": 1800,
        "description": "Dramatic cliffs plunging into turquoise waters, with colorful villages and fresh limoncello.",
        "rating": 4.8, "lat": 40.6340, "lon": 14.6027,
        "highlights": ["Positano", "Ravello Gardens", "Blue Grotto", "Fresh Seafood"],
        "best_time": "May–Sep", "currency": "EUR", "language": "Italian"
    },
    {
        "id": 6, "name": "Marrakech", "country": "Morocco",
        "image": "https://images.unsplash.com/photo-1539650116574-75c0c6d73f6e?w=600",
        "types": ["solo", "couple", "family"], "interests": ["history", "food", "culture", "shopping"],
        "budget_range": "low", "min_budget": 600,
        "description": "Labyrinthine souks, stunning riads, aromatic spice markets and Saharan adventures.",
        "rating": 4.6, "lat": 31.6295, "lon": -7.9811,
        "highlights": ["Djemaa el-Fna", "Majorelle Garden", "Medina Souks", "Atlas Mountains"],
        "best_time": "Mar–May, Sep–Nov", "currency": "MAD", "language": "Arabic/French"
    },
    {
        "id": 7, "name": "Queenstown", "country": "New Zealand",
        "image": "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=600",
        "types": ["solo", "couple", "family"], "interests": ["adventure", "nature", "mountains"],
        "budget_range": "medium", "min_budget": 1500,
        "description": "The adventure capital of the world — bungee jumping, skiing and fjord cruises.",
        "rating": 4.8, "lat": -45.0312, "lon": 168.6626,
        "highlights": ["Milford Sound", "Bungee Jump", "Skyline Gondola", "Lake Wakatipu"],
        "best_time": "Dec–Feb", "currency": "NZD", "language": "English"
    },
    {
        "id": 8, "name": "Goa", "country": "India",
        "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=600",
        "types": ["solo", "couple", "family"], "interests": ["beach", "food", "nightlife", "history"],
        "budget_range": "low", "min_budget": 300,
        "description": "Sun-soaked beaches, Portuguese architecture, fresh seafood and vibrant beach shacks.",
        "rating": 4.5, "lat": 15.2993, "lon": 74.1240,
        "highlights": ["Calangute Beach", "Old Goa Churches", "Dudhsagar Falls", "Night Markets"],
        "best_time": "Nov–Mar", "currency": "INR", "language": "Konkani/English"
    },
    {
        "id": 9, "name": "Iceland", "country": "Iceland",
        "image": "https://images.unsplash.com/photo-1474690455603-a369ec1293f9?w=600",
        "types": ["solo", "couple"], "interests": ["nature", "adventure", "photography"],
        "budget_range": "high", "min_budget": 3000,
        "description": "Northern lights, geysers, waterfalls, volcanic landscapes and midnight sun.",
        "rating": 4.9, "lat": 64.9631, "lon": -19.0208,
        "highlights": ["Northern Lights", "Blue Lagoon", "Golden Circle", "Jökulsárlón Glacier"],
        "best_time": "Jun–Aug (midnight sun), Sep–Mar (aurora)", "currency": "ISK", "language": "Icelandic"
    },
    {
        "id": 10, "name": "Bangkok", "country": "Thailand",
        "image": "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=600",
        "types": ["solo", "couple", "family"], "interests": ["food", "history", "culture", "shopping"],
        "budget_range": "low", "min_budget": 400,
        "description": "Dazzling temples, street food paradise, rooftop bars and bustling night markets.",
        "rating": 4.6, "lat": 13.7563, "lon": 100.5018,
        "highlights": ["Grand Palace", "Wat Pho", "Chatuchak Market", "Floating Markets"],
        "best_time": "Nov–Mar", "currency": "THB", "language": "Thai"
    },
    {
        "id": 11, "name": "Maldives", "country": "Maldives",
        "image": "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=600",
        "types": ["couple", "family"], "interests": ["beach", "luxury", "diving", "nature"],
        "budget_range": "high", "min_budget": 3000,
        "description": "Crystal-clear lagoons, overwater bungalows, coral reefs and pure tropical bliss.",
        "rating": 4.9, "lat": 3.2028, "lon": 73.2207,
        "highlights": ["Overwater Villas", "Snorkeling", "Dolphin Watching", "Bioluminescent Beach"],
        "best_time": "Nov–Apr", "currency": "MVR", "language": "Dhivehi"
    },
    {
        "id": 12, "name": "Prague", "country": "Czech Republic",
        "image": "https://images.unsplash.com/photo-1541849546-216549ae216d?w=600",
        "types": ["solo", "couple", "family"], "interests": ["history", "food", "culture", "architecture"],
        "budget_range": "medium", "min_budget": 800,
        "description": "Fairy-tale medieval old town, Gothic cathedrals, hearty food and legendary craft beer.",
        "rating": 4.7, "lat": 50.0755, "lon": 14.4378,
        "highlights": ["Charles Bridge", "Old Town Square", "Prague Castle", "Beer Spas"],
        "best_time": "Apr–Jun, Sep–Oct", "currency": "CZK", "language": "Czech"
    },
]

ITINERARY_TEMPLATES = {
    "beach": [
        {"time": "08:00", "activity": "Sunrise beach walk & morning swim", "type": "leisure"},
        {"time": "10:00", "activity": "Local breakfast at seaside café", "type": "food"},
        {"time": "12:00", "activity": "Water sports / snorkeling excursion", "type": "adventure"},
        {"time": "14:00", "activity": "Seafood lunch at beach shack", "type": "food"},
        {"time": "16:00", "activity": "Beach relaxation & sunset photography", "type": "leisure"},
        {"time": "19:00", "activity": "Beachfront dinner & cocktails", "type": "food"},
    ],
    "history": [
        {"time": "09:00", "activity": "Guided tour of main heritage sites", "type": "culture"},
        {"time": "11:30", "activity": "Visit local museum / archaeological site", "type": "culture"},
        {"time": "13:00", "activity": "Traditional lunch in old quarter", "type": "food"},
        {"time": "15:00", "activity": "Explore ancient temples / monuments", "type": "culture"},
        {"time": "17:30", "activity": "Sunset at a historic viewpoint", "type": "leisure"},
        {"time": "20:00", "activity": "Cultural dinner show", "type": "food"},
    ],
    "nature": [
        {"time": "07:00", "activity": "Early morning nature hike / trek", "type": "adventure"},
        {"time": "10:00", "activity": "Wildlife spotting & photography", "type": "adventure"},
        {"time": "12:30", "activity": "Picnic lunch in scenic spot", "type": "food"},
        {"time": "14:00", "activity": "Visit national park / waterfall", "type": "adventure"},
        {"time": "17:00", "activity": "Sunset viewpoint hike", "type": "leisure"},
        {"time": "19:30", "activity": "Campfire dinner / local eatery", "type": "food"},
    ],
    "food": [
        {"time": "09:00", "activity": "Local market food tour", "type": "food"},
        {"time": "11:00", "activity": "Cooking class with local chef", "type": "food"},
        {"time": "13:30", "activity": "Restaurant lunch – signature dish", "type": "food"},
        {"time": "15:30", "activity": "Street food walking tour", "type": "food"},
        {"time": "18:00", "activity": "Sunset rooftop wine tasting", "type": "leisure"},
        {"time": "20:00", "activity": "Fine dining dinner experience", "type": "food"},
    ],
    "adventure": [
        {"time": "07:00", "activity": "Extreme sports / zip-lining / bungee", "type": "adventure"},
        {"time": "10:00", "activity": "Mountain biking / rock climbing", "type": "adventure"},
        {"time": "12:30", "activity": "Energy-packed lunch at base camp", "type": "food"},
        {"time": "14:00", "activity": "Kayaking / white-water rafting", "type": "adventure"},
        {"time": "17:00", "activity": "Paragliding / sunset skydive", "type": "adventure"},
        {"time": "20:00", "activity": "Celebratory dinner with new friends", "type": "food"},
    ],
    "default": [
        {"time": "09:00", "activity": "Hotel breakfast & orientation walk", "type": "leisure"},
        {"time": "10:30", "activity": "Visit top local attraction", "type": "culture"},
        {"time": "13:00", "activity": "Lunch at a popular local restaurant", "type": "food"},
        {"time": "15:00", "activity": "Afternoon excursion / sightseeing", "type": "culture"},
        {"time": "18:00", "activity": "Sunset at a scenic spot", "type": "leisure"},
        {"time": "20:00", "activity": "Dinner and evening stroll", "type": "food"},
    ],
}

# ──────────────────────────────────────────────
# DATABASE
# ──────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS trips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        destination TEXT NOT NULL,
        country TEXT,
        budget REAL,
        days INTEGER,
        travel_type TEXT,
        interests TEXT,
        itinerary TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trip_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        amount REAL NOT NULL,
        date TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (trip_id) REFERENCES trips(id)
    )''')
    conn.commit()
    conn.close()

def hash_password(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

# ──────────────────────────────────────────────
# RECOMMENDATION ENGINE
# ──────────────────────────────────────────────
def recommend_destinations(budget, travel_type, interests, num=6):
    budget = float(budget)
    scores = []
    for dest in DESTINATIONS:
        score = 0
        # Budget scoring
        if dest['min_budget'] <= budget:
            budget_ratio = budget / dest['min_budget']
            score += min(budget_ratio * 10, 30)
        else:
            continue  # Skip unaffordable destinations
        # Travel type scoring
        if travel_type in dest['types']:
            score += 25
        # Interest scoring
        matched = sum(1 for i in interests if i in dest['interests'])
        score += matched * 15
        # Rating bonus
        score += (dest['rating'] - 4.0) * 10
        scores.append((dest, score))
    scores.sort(key=lambda x: x[1], reverse=True)
    return [d for d, s in scores[:num]]

def generate_itinerary(destination_name, days, interests):
    itinerary = {}
    primary_interest = interests[0] if interests else 'default'
    template = ITINERARY_TEMPLATES.get(primary_interest, ITINERARY_TEMPLATES['default'])
    dest_data = next((d for d in DESTINATIONS if d['name'] == destination_name), None)
    highlights = dest_data['highlights'] if dest_data else []
    for day in range(1, int(days) + 1):
        day_activities = []
        for i, slot in enumerate(template):
            highlight = highlights[(day + i - 1) % len(highlights)] if highlights else ''
            activity = slot.copy()
            if highlight and i == 0:
                activity['activity'] = f"Visit {highlight} – {slot['activity']}"
            day_activities.append(activity)
        itinerary[f"Day {day}"] = day_activities
    return itinerary

# ──────────────────────────────────────────────
# ROUTES
# ──────────────────────────────────────────────
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if not name or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')
        conn = get_db()
        existing = conn.execute('SELECT id FROM users WHERE email=?', (email,)).fetchone()
        if existing:
            conn.close()
            flash('Email already registered.', 'error')
            return render_template('register.html')
        conn.execute('INSERT INTO users (name, email, password) VALUES (?,?,?)',
                     (name, email, hash_password(password)))
        conn.commit()
        conn.close()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email=? AND password=?',
                            (email, hash_password(password))).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

def get_user_trips(user_id):
    conn = get_db()
    trips = conn.execute('SELECT * FROM trips WHERE user_id=? ORDER BY created_at DESC',
                         (user_id,)).fetchall()
    conn.close()
    return trips

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    trips = get_user_trips(session['user_id'])
    return render_template('dashboard.html', trips=trips, destinations=DESTINATIONS[:6], sidebar_trips=trips)

@app.route('/preferences', methods=['GET', 'POST'])
def preferences():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        session['pref_budget'] = request.form.get('budget')
        session['pref_travel_type'] = request.form.get('travel_type')
        session['pref_interests'] = request.form.getlist('interests')
        session['pref_days'] = request.form.get('days')
        return redirect(url_for('recommend'))
    trips = get_user_trips(session['user_id'])
    return render_template('preferences.html', sidebar_trips=trips)

@app.route('/recommend')
def recommend():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    budget = session.get('pref_budget', 1000)
    travel_type = session.get('pref_travel_type', 'solo')
    interests = session.get('pref_interests', ['beach'])
    days = session.get('pref_days', 5)
    recommended = recommend_destinations(budget, travel_type, interests)
    trips = get_user_trips(session['user_id'])
    return render_template('results.html',
                           destinations=recommended,
                           budget=budget,
                           travel_type=travel_type,
                           interests=interests,
                           days=days,
                           sidebar_trips=trips)

@app.route('/itinerary/<int:dest_id>')
def itinerary(dest_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    dest = next((d for d in DESTINATIONS if d['id'] == dest_id), None)
    if not dest:
        flash('Destination not found.', 'error')
        return redirect(url_for('recommend'))
    days = int(session.get('pref_days', 5))
    interests = session.get('pref_interests', ['default'])
    plan = generate_itinerary(dest['name'], days, interests)
    budget = float(session.get('pref_budget', 1000))
    daily_budget = budget / days if days else budget
    trips = get_user_trips(session['user_id'])
    return render_template('itinerary.html', dest=dest, plan=plan, days=days,
                           budget=budget, daily_budget=round(daily_budget, 2),
                           interests=interests, sidebar_trips=trips)

@app.route('/save_trip', methods=['POST'])
def save_trip():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    data = request.get_json()
    conn = get_db()
    conn.execute('''INSERT INTO trips (user_id, destination, country, budget, days, travel_type, interests, itinerary)
                    VALUES (?,?,?,?,?,?,?,?)''',
                 (session['user_id'], data.get('destination'), data.get('country'),
                  data.get('budget'), data.get('days'), data.get('travel_type'),
                  json.dumps(data.get('interests', [])), json.dumps(data.get('itinerary', {}))))
    conn.commit()
    trip_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
    conn.close()
    return jsonify({'success': True, 'trip_id': trip_id})

@app.route('/trip/<int:trip_id>')
def view_trip(trip_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    trip = conn.execute('SELECT * FROM trips WHERE id=? AND user_id=?',
                        (trip_id, session['user_id'])).fetchone()
    expenses = conn.execute('SELECT * FROM expenses WHERE trip_id=? ORDER BY date DESC',
                            (trip_id,)).fetchall()
    conn.close()
    if not trip:
        flash('Trip not found.', 'error')
        return redirect(url_for('dashboard'))
    plan = json.loads(trip['itinerary']) if trip['itinerary'] else {}
    interests = json.loads(trip['interests']) if trip['interests'] else []
    dest = next((d for d in DESTINATIONS if d['name'] == trip['destination']), {})
    total_expense = sum(e['amount'] for e in expenses)
    sidebar_trips = get_user_trips(session['user_id'])
    return render_template('itinerary.html', dest=dest, plan=plan, days=trip['days'],
                           budget=trip['budget'], daily_budget=round(trip['budget']/max(trip['days'],1), 2),
                           interests=interests, trip_id=trip_id, expenses=expenses,
                           total_expense=total_expense, sidebar_trips=sidebar_trips)

@app.route('/add_expense', methods=['POST'])
def add_expense():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    data = request.get_json()
    conn = get_db()
    conn.execute('''INSERT INTO expenses (trip_id, user_id, category, description, amount)
                    VALUES (?,?,?,?,?)''',
                 (data['trip_id'], session['user_id'], data['category'],
                  data.get('description', ''), data['amount']))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/delete_trip/<int:trip_id>', methods=['POST'])
def delete_trip(trip_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    conn = get_db()
    conn.execute('DELETE FROM trips WHERE id=? AND user_id=?', (trip_id, session['user_id']))
    conn.execute('DELETE FROM expenses WHERE trip_id=?', (trip_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/destinations')
def api_destinations():
    return jsonify(DESTINATIONS)

@app.route('/explore')
def explore():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    trips = get_user_trips(session['user_id'])
    return render_template('explore.html', destinations=DESTINATIONS, trips=trips, sidebar_trips=trips)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id=?', (session['user_id'],)).fetchone()
    trips = conn.execute('SELECT * FROM trips WHERE user_id=? ORDER BY created_at DESC',
                         (session['user_id'],)).fetchall()
    total_expense = conn.execute(
        'SELECT COALESCE(SUM(amount),0) FROM expenses WHERE user_id=?',
        (session['user_id'],)).fetchone()[0]
    conn.close()
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        if name and len(name) >= 2:
            conn = get_db()
            conn.execute('UPDATE users SET name=? WHERE id=?', (name, session['user_id']))
            conn.commit()
            conn.close()
            session['user_name'] = name
            flash('Profile updated!', 'success')
        return redirect(url_for('profile'))
    return render_template('profile.html', user=user, trips=trips, total_expense=total_expense, sidebar_trips=trips)

# ── Chatbot Assistant ──────────────────────────
CHATBOT_RESPONSES = {
    'hello': "Hello! I'm TravaBot 🤖 your AI travel assistant. Ask me about destinations, budgets, or trip planning!",
    'hi': "Hey there! 👋 Ready to explore the world? Ask me anything about travel!",
    'budget': "💡 Budget tips:\n• Southeast Asia (Bali, Bangkok, Goa): $30-60/day\n• Europe (Prague, Santorini): $80-150/day\n• Oceania/Iceland: $150-250/day",
    'best': "🌟 Top-rated destinations right now:\n1. Santorini, Greece ⭐ 4.9\n2. Kyoto, Japan ⭐ 4.9\n3. Iceland ⭐ 4.9\n4. Maldives ⭐ 4.9",
    'visa': "🛂 Most countries require a valid passport. Check your specific country's requirements at IATA Travel Centre or your government's travel portal.",
    'packing': "🎒 Packing essentials:\n• Travel adapter & power bank\n• Copies of important documents\n• Travel insurance policy\n• Lightweight clothing layers\n• Reusable water bottle",
    'beach': "🏖️ Best beach destinations in our catalog:\n• Maldives – crystal lagoons\n• Bali – surf & rice terraces\n• Santorini – volcanic black/red beaches\n• Goa – lively beach shacks",
    'mountain': "⛰️ Top mountain/adventure destinations:\n• Patagonia – dramatic glaciers & peaks\n• Queenstown, NZ – adventure capital\n• Iceland – volcanic landscapes",
    'food': "🍜 Foodie paradise destinations:\n• Bangkok – street food capital\n• Kyoto – refined Japanese cuisine\n• Marrakech – aromatic spice markets\n• Amalfi Coast – fresh seafood & pasta",
    'solo': "🧳 Great solo travel destinations:\n• Bali – welcoming community\n• Kyoto – safe, easy to navigate\n• Bangkok – buzzing social scene\n• Iceland – epic self-drive routes",
    'couple': "💑 Most romantic destinations:\n• Santorini – sunsets over Aegean\n• Maldives – overwater bungalows\n• Amalfi Coast – cliffside villages\n• Kyoto – cherry blossom strolls",
    'family': "👨‍👩‍👧 Family-friendly picks:\n• Bali – cultural activities for all ages\n• Bangkok – temples & markets\n• Prague – fairy-tale architecture\n• Queenstown – adventure for everyone",
    'save': "💾 You can save any itinerary by clicking the 'Save This Trip' button on the itinerary page. Saved trips appear in your sidebar and profile!",
    'weather': "🌤️ Check the weather widget on any itinerary page! You can also look up real-time conditions on weather.com for your destination.",
    'insurance': "🛡️ Travel insurance is highly recommended! It typically covers:\n• Medical emergencies\n• Trip cancellation\n• Lost luggage\n• Emergency evacuation",
    'currency': "💱 Currency tips:\n• Notify your bank before traveling\n• Avoid airport exchange kiosks (high fees)\n• Use ATMs at your destination for best rates\n• Consider a travel credit card with no FX fees",
    'default': "🤔 I'm not sure about that, but I can help with:\n• Destination recommendations\n• Budget planning\n• Packing tips\n• Travel type advice (solo/couple/family)\n\nTry asking about 'beaches', 'budget', 'packing', or 'best destinations'!"
}

def get_chatbot_reply(message):
    msg = message.lower().strip()
    for key, response in CHATBOT_RESPONSES.items():
        if key in msg:
            return response
    # Check destination names
    for dest in DESTINATIONS:
        if dest['name'].lower() in msg:
            return (f"📍 **{dest['name']}, {dest['country']}**\n\n"
                    f"{dest['description']}\n\n"
                    f"• Best time: {dest['best_time']}\n"
                    f"• Budget from: ${dest['min_budget']}\n"
                    f"• Rating: ⭐ {dest['rating']}\n"
                    f"• Highlights: {', '.join(dest['highlights'][:3])}")
    return CHATBOT_RESPONSES['default']

@app.route('/api/chat', methods=['POST'])
def chat():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    data = request.get_json()
    message = data.get('message', '').strip()
    if not message:
        return jsonify({'reply': 'Please type a message!'})
    reply = get_chatbot_reply(message)
    return jsonify({'reply': reply})

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('404.html', error=500), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
