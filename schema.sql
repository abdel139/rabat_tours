-- Drop tables if they already exist
DROP TABLE IF EXISTS tour_schedule;
DROP TABLE IF EXISTS reservations;
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS tours;
DROP TABLE IF EXISTS users;

-- Users Table (Guides and Participants)
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL, -- Can be 'guide' or 'participant'
    languages TEXT, -- Used only for guides (e.g., 'Italian, English')
    profile_photo TEXT
);

-- Tours Table
CREATE TABLE tours (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    meeting_point TEXT NOT NULL,
    duration INTEGER NOT NULL,
    language TEXT NOT NULL,
    max_participants INTEGER NOT NULL,
    stops TEXT NOT NULL,
    guide_id INTEGER NOT NULL,
    FOREIGN KEY (guide_id) REFERENCES users(id)
);

-- Tour Schedule Table
CREATE TABLE tour_schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tour_id INTEGER NOT NULL,
    day_of_week TEXT NOT NULL,
    start_time TEXT NOT NULL,
    FOREIGN KEY (tour_id) REFERENCES tours(id)
);

-- Reservations Table (Participants)
CREATE TABLE reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tour_id INTEGER NOT NULL,
    participant_id INTEGER NOT NULL,
    tour_date DATE NOT NULL,
    num_people INTEGER NOT NULL,
    guests_names TEXT, -- We save the names of extra guests separated by commas
    FOREIGN KEY (tour_id) REFERENCES tours(id),
    FOREIGN KEY (participant_id) REFERENCES users(id)
);

-- Final Reports Table (Guides)
CREATE TABLE reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tour_id INTEGER NOT NULL,
    tour_date DATE NOT NULL,
    actual_participants INTEGER NOT NULL,
    photo_filename TEXT NOT NULL,
    FOREIGN KEY (tour_id) REFERENCES tours(id)
);