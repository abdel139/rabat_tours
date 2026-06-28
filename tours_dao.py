import sqlite3

DB_NAME = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# --- TOUR SEARCH AND RETRIEVAL ---

def get_filtered_tours(language_filter, duration_filter, day_filter):
    conn = get_db_connection()
    query = "SELECT DISTINCT tours.*, users.first_name, users.last_name FROM tours JOIN users ON tours.guide_id = users.id"
    conditions = []
    parameters = []

    if day_filter:
        query += " JOIN tour_schedule ON tours.id = tour_schedule.tour_id"
        conditions.append("tour_schedule.day_of_week = ?")
        parameters.append(day_filter)
    if language_filter:
        conditions.append("tours.language = ?")
        parameters.append(language_filter)
    if duration_filter:
        conditions.append("tours.duration <= ?")
        parameters.append(int(duration_filter))

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
        
    query += " ORDER BY tours.id DESC"
    tours = conn.execute(query, parameters).fetchall()
    conn.close()
    return tours

def get_tour_details_with_guide(tour_id):
    conn = get_db_connection()
    tour = conn.execute('''
        SELECT tours.*, users.first_name, users.last_name 
        FROM tours 
        JOIN users ON tours.guide_id = users.id 
        WHERE tours.id = ?
    ''', (tour_id,)).fetchone()
    conn.close()
    return tour

def get_tour_by_id(tour_id):
    conn = get_db_connection()
    tour = conn.execute('SELECT * FROM tours WHERE id = ?', (tour_id,)).fetchone()
    conn.close()
    return tour

def get_tour_by_guide(tour_id, guide_id):
    conn = get_db_connection()
    tour = conn.execute('SELECT * FROM tours WHERE id = ? AND guide_id = ?', (tour_id, guide_id)).fetchone()
    conn.close()
    return tour

def get_guide_tours(guide_id):
    conn = get_db_connection()
    tours = conn.execute('SELECT * FROM tours WHERE guide_id = ?', (guide_id,)).fetchall()
    conn.close()
    return tours

# --- SCHEDULE ---

def get_tour_schedule(tour_id):
    conn = get_db_connection()
    schedule = conn.execute('SELECT * FROM tour_schedule WHERE tour_id = ?', (tour_id,)).fetchall()
    conn.close()
    return schedule

def add_tour_schedule(tour_id, day, time_val):
    conn = get_db_connection()
    conn.execute('INSERT INTO tour_schedule (tour_id, day_of_week, start_time) VALUES (?, ?, ?)', (tour_id, day, time_val))
    conn.commit()
    conn.close()

def delete_tour_schedule(tour_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM tour_schedule WHERE tour_id = ?', (tour_id,))
    conn.commit()
    conn.close()

# --- RESERVATIONS ---

def get_booked_seats_for_date(tour_id, date_str):
    conn = get_db_connection()
    res = conn.execute('SELECT SUM(num_people) as total FROM reservations WHERE tour_id = ? AND tour_date = ?', (tour_id, date_str)).fetchone()
    conn.close()
    return res['total'] if res['total'] else 0

def create_reservation(tour_id, participant_id, tour_date, num_people, guests_str):
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO reservations (tour_id, participant_id, tour_date, num_people, guests_names) VALUES (?, ?, ?, ?, ?)',
        (tour_id, participant_id, tour_date, num_people, guests_str)
    )
    conn.commit()
    conn.close()

def get_reservations_for_tour(tour_id):
    conn = get_db_connection()
    res = conn.execute('''
        SELECT r.id, r.tour_date, r.num_people, r.guests_names, u.first_name, u.last_name
        FROM reservations r
        JOIN users u ON r.participant_id = u.id
        WHERE r.tour_id = ?
        ORDER BY r.tour_date ASC
    ''', (tour_id,)).fetchall()
    conn.close()
    return res

def get_participant_reservations(participant_id):
    conn = get_db_connection()
    res = conn.execute('''
        SELECT r.*, t.title, t.meeting_point 
        FROM reservations r
        JOIN tours t ON r.tour_id = t.id
        WHERE r.participant_id = ?
        ORDER BY r.tour_date ASC
    ''', (participant_id,)).fetchall()
    conn.close()
    return res

def get_reservation_by_id_and_participant(res_id, participant_id):
    conn = get_db_connection()
    res = conn.execute('SELECT tour_date FROM reservations WHERE id = ? AND participant_id = ?', (res_id, participant_id)).fetchone()
    conn.close()
    return res

def delete_reservation(res_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM reservations WHERE id = ?', (res_id,))
    conn.commit()
    conn.close()

def count_reservations_for_tour(tour_id):
    conn = get_db_connection()
    count = conn.execute('SELECT COUNT(*) as count FROM reservations WHERE tour_id = ?', (tour_id,)).fetchone()['count']
    conn.close()
    return count

# --- TOUR CREATION AND MODIFICATION ---

def create_tour(title, description, meeting_point, duration, language, max_participants, stops, guide_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO tours (title, description, meeting_point, duration, language, max_participants, stops, guide_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (title, description, meeting_point, duration, language, max_participants, stops, guide_id))
    tour_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return tour_id

def update_tour_partial(tour_id, title, description, stops):
    conn = get_db_connection()
    conn.execute('UPDATE tours SET title = ?, description = ?, stops = ? WHERE id = ?', (title, description, stops, tour_id))
    conn.commit()
    conn.close()

def update_tour_full(tour_id, title, description, meeting_point, duration, language, max_participants, stops):
    conn = get_db_connection()
    conn.execute('''
        UPDATE tours SET title = ?, description = ?, meeting_point = ?, duration = ?, language = ?, max_participants = ?, stops = ?
        WHERE id = ?
    ''', (title, description, meeting_point, duration, language, max_participants, stops, tour_id))
    conn.commit()
    conn.close()

# --- REPORTS ---

def get_submitted_reports_for_guide(guide_id):
    conn = get_db_connection()
    reports_db = conn.execute('''
        SELECT r.tour_id, r.tour_date 
        FROM reports r
        JOIN tours t ON r.tour_id = t.id
        WHERE t.guide_id = ?
    ''', (guide_id,)).fetchall()
    conn.close()
    return reports_db

def check_report_exists(tour_id, date_str):
    conn = get_db_connection()
    existing = conn.execute('SELECT id FROM reports WHERE tour_id = ? AND tour_date = ?', (tour_id, date_str)).fetchone()
    conn.close()
    return existing

def create_report(tour_id, date_str, actual_participants, filename):
    conn = get_db_connection()
    conn.execute('INSERT INTO reports (tour_id, tour_date, actual_participants, photo_filename) VALUES (?, ?, ?, ?)',
                 (tour_id, date_str, actual_participants, filename))
    conn.commit()
    conn.close()

# --- ADMINISTRATOR ---

def get_tours_count():
    conn = get_db_connection()
    count = conn.execute("SELECT COUNT(*) as count FROM tours").fetchone()['count']
    conn.close()
    return count

def get_reservations_by_language():
    conn = get_db_connection()
    res = conn.execute('''
        SELECT t.language, COUNT(r.id) as total_reservations
        FROM reservations r
        JOIN tours t ON r.tour_id = t.id
        GROUP BY t.language
        ORDER BY total_reservations DESC
    ''').fetchall()
    conn.close()
    return res

def get_total_reservations():
    """Counts the absolute total number of reservations across all tours."""
    conn = get_db_connection() 
    result = conn.execute("SELECT COUNT(*) as count FROM reservations").fetchone()
    count = result['count'] if result else 0
    
    conn.close()
    return count

def get_participant_reservations_by_date(participant_id, tour_date):
    """Recupera le prenotazioni dell'utente per una data specifica includendo la durata del tour."""
    conn = get_db_connection()
    res = conn.execute('''
        SELECT r.tour_id, t.duration
        FROM reservations r
        JOIN tours t ON r.tour_id = t.id
        WHERE r.participant_id = ? AND r.tour_date = ?
    ''', (participant_id, tour_date)).fetchall()
    conn.close()
    return res

def get_tour_time_by_day(tour_id, day_of_week):
    """Recupera l'orario di inizio di un tour in un giorno specifico della settimana."""
    conn = get_db_connection()
    res = conn.execute('''
        SELECT start_time FROM tour_schedule 
        WHERE tour_id = ? AND day_of_week = ?
    ''', (tour_id, day_of_week)).fetchone()
    conn.close()
    return res['start_time'] if res else None