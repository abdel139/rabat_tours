import sqlite3
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

connection = sqlite3.connect('database.db')

with open('schema.sql') as f:
    connection.executescript(f.read())

cursor = connection.cursor()

# --- INSERT GUIDES (2) ---
cursor.execute(
    "INSERT INTO users (first_name, last_name, email, password, role, languages) VALUES (?, ?, ?, ?, ?, ?)",
    ('Ahmed', 'Benali', 'ahmed@guide.com', generate_password_hash('password123'), 'guide', 'Italian, French, Arabic')
)
guida1_id = cursor.lastrowid

cursor.execute(
    "INSERT INTO users (first_name, last_name, email, password, role, languages) VALUES (?, ?, ?, ?, ?, ?)",
    ('Sara', 'El Fassi', 'sara@guide.com', generate_password_hash('password123'), 'guide', 'English, Spanish')
)
guida2_id = cursor.lastrowid


# --- INSERT PARTICIPANTS (3) ---
cursor.execute(
    "INSERT INTO users (first_name, last_name, email, password, role) VALUES (?, ?, ?, ?, ?)",
    ('Marco', 'Rossi', 'marco@test.com', generate_password_hash('pass'), 'participant')
)
part1_id = cursor.lastrowid

cursor.execute(
    "INSERT INTO users (first_name, last_name, email, password, role) VALUES (?, ?, ?, ?, ?)",
    ('Giulia', 'Bianchi', 'giulia@test.com', generate_password_hash('pass'), 'participant')
)
part2_id = cursor.lastrowid

cursor.execute(
    "INSERT INTO users (first_name, last_name, email, password, role) VALUES (?, ?, ?, ?, ?)",
    ('John', 'Smith', 'john@test.com', generate_password_hash('pass'), 'participant')
)
part3_id = cursor.lastrowid


# --- INSERT ADMINISTRATOR ---
cursor.execute(
    "INSERT INTO users (first_name, last_name, email, password, role) VALUES (?, ?, ?, ?, ?)",
    ('Admin', 'Supervisor', 'admin@rabattours.com', generate_password_hash('admin'), 'admin')
)


# --- INSERT TOURS ---
# Tour 1 (Ahmed)
cursor.execute(
    """INSERT INTO tours (title, description, meeting_point, duration, language, max_participants, stops, guide_id) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
    ('Secrets of the Kasbah of the Udayas', 'A journey into the heart of the fortress.', 'Kasbah Entrance', 90, 'Italian', 10, 'Bab Gate, Gardens, Café, Lighthouse', guida1_id)
)
tour1_id = cursor.lastrowid
cursor.executemany("INSERT INTO tour_schedule (tour_id, day_of_week, start_time) VALUES (?, ?, ?)",
                   [(tour1_id, 'Monday', '10:00'), (tour1_id, 'Thursday', '15:30')])

# Tour 2 (Sara)
cursor.execute(
    """INSERT INTO tours (title, description, meeting_point, duration, language, max_participants, stops, guide_id) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
    ('Historic Rabat: Hassan Tower', 'Explore the iconic monuments.', 'Tower Square', 120, 'English', 15, 'Tower, Mausoleum, Walls, Gardens', guida2_id)
)
tour2_id = cursor.lastrowid
cursor.executemany("INSERT INTO tour_schedule (tour_id, day_of_week, start_time) VALUES (?, ?, ?)",
                   [(tour2_id, 'Saturday', '09:00'), (tour2_id, 'Sunday', '11:00')])

# Tour 3 (Ahmed)
cursor.execute(
    """INSERT INTO tours (title, description, meeting_point, duration, language, max_participants, stops, guide_id) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
    ('Discover the Medina', 'A journey through the old streets of the medina.', 'Medina Entrance', 90, 'French', 10, 'Narrow streets, Souks, Café, Square', guida1_id)
)
tour3_id = cursor.lastrowid
cursor.executemany("INSERT INTO tour_schedule (tour_id, day_of_week, start_time) VALUES (?, ?, ?)",
                   [(tour3_id, 'Monday', '10:00'), (tour3_id, 'Thursday', '15:30')])


# --- INSERT DUMMY RESERVATIONS ---
today = datetime.now()
past_date = (today - timedelta(days=3)).strftime('%Y-%m-%d')
future_date = (today + timedelta(days=5)).strftime('%Y-%m-%d')

# PAST reservation (To show "Submit Report" button for Ahmed)
cursor.execute(
    "INSERT INTO reservations (tour_id, participant_id, tour_date, num_people, guests_names) VALUES (?, ?, ?, ?, ?)",
    (tour1_id, part1_id, past_date, 2, "Anna Rossi")
)
# FUTURE reservation for Ahmed
cursor.execute(
    "INSERT INTO reservations (tour_id, participant_id, tour_date, num_people, guests_names) VALUES (?, ?, ?, ?, ?)",
    (tour2_id, part2_id, future_date, 3, "Luca Verdi, Marta Neri")
)

# FUTURE reservation (For Sara)
cursor.execute(
    "INSERT INTO reservations (tour_id, participant_id, tour_date, num_people, guests_names) VALUES (?, ?, ?, ?, ?)",
    (tour2_id, part2_id, future_date, 3, "Luca Verdi, Marta Neri")
)

connection.commit()
connection.close()

print("Database successfully initialized: 2 Guides, 3 Participants, 1 Admin, Tours and Reservations added.")