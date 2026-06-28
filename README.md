# Rabat Walking Tours - IWA Project

Web application developed for the *Introduction to Web Applications* exam.
The platform allows the management of "Free Walking Tours" in the city of Rabat, offering distinct interfaces for Participants, Tour Guides, and Administrators.

## Technologies Used

* **Backend:** Python 3, Flask, Flask-Login, Werkzeug (for password security)
* **Database:** SQLite3
* **Frontend:** HTML5, Bootstrap 5, Jinja2, Vanilla JavaScript (for asynchronous calls)
* **Architectural Pattern:** MVC (Model-View-Controller) implementing the DAO (Data Access Object) pattern to separate business logic from data access.

## Project Structure

The code has been engineered by separating responsibilities to ensure scalability and clean code:

* `app.py`: The main Controller. It handles routing, user sessions, and file uploads. It does not contain direct SQL queries.
* `models.py`: Contains the definition of the `User` class for Flask-Login.
* `users_dao.py`: Handles all database operations related to users (creation, login, counting).
* `tours_dao.py`: Handles complex queries for tours, schedules, bookings, and reports.
* `init_db.py`: Database initialization script. It creates tables (dropping old ones) and populates the system with the required test data.
* `schema.sql`: Database definition schema (DDL).
* `templates/`: Folder containing the HTML views (Jinja2).
* `static/`: Folder for static resources (tour images, report photos, SVG logo).

## Setup Instructions

1. **Prerequisites:**
Ensure Python is installed along with the following packages (you can install them via terminal):
```
pip install Flask Flask-Login Werkzeug

```


2. **Database Initialization:**
Before starting the app for the first time (or to reset the data), run the initialization script. This will create the `database.db` file and generate the test users:
```
python init_db.py

```


3. **Starting the Server:**
Run the Flask application with the following command:
```
python app.py

```


The application will be available at: `http://127.0.0.1:5000/`

##  URL for the website 

`https://abdelkbir.pythonanywhere.com/`

## Pre-registered Test Credentials

The `init_db.py` script automatically populates the database with the following accounts to facilitate the evaluation and testing of various features. All plain-text passwords are **`password123`** (saved in the DB via cryptographic hash).

### Administrator (Final Exam Task)

| Role | Email | Password | Notes |
| --- | --- | --- | --- |
| **Admin** | `admin@rabattours.com` | `admin123` | Has access to `/admin` to view global statistics (total guides, users, tours, and bookings grouped by language). |

### Tour Guides (2 Accounts)

| Name | Email | Password | Languages | Notes for Testing |
| --- | --- | --- | --- | --- |
| **Ahmed** | `ahmed@guide.com` | `password123` | Arabic, French | Already has a created tour. **Has a past date with active bookings** and is ready to test the *Post-Tour Report* feature. |
| **Sara** | `sara@guide.com` | `password123` | English, Spanish | Already has a created tour. No past bookings, making it ideal for testing the *tour info modification* feature. |

### Participants (3 Accounts)

| Name | Email | Password | Notes for Testing |
| --- | --- | --- | --- |
| **Mario** | `mario@email.com` | `password123` | Has an active future booking. Ideal for testing the *Cancellation within 24 hours* logic. |
| **Luigi** | `luigi@email.com` | `password123` | Clean user account to test new bookings. |
| **Giulia** | `giulia@email.com` | `password123` | Clean user account to test new bookings. |

## Quick Testing Guide (For the Evaluator)

Here is a recommended path to test the critical requirements of the project:

1. **Public View & Filters:**
* Navigate the homepage without logging in.
* Use the combined filters (e.g., set Language to "French" and Day to "Sunday").


2. **Create/Edit Tour (Blocking Rule):**
* Log in as **Sara** (`sara@guide.com`). Try to edit her tour (all fields are fully editable).
* Log in as **Ahmed** (`ahmed@guide.com`). Try to edit his tour (critical fields like meeting point and schedule are blocked because he already has active bookings).


3. **Post-Tour Report (Mandatory Guide Requirement):**
* Log in as **Ahmed** (`ahmed@guide.com`).
* In the Guide Dashboard, locate the grayed-out date block (past date) that already has booked participants.
* Click the **"📸 Send Report"** button to test the actual attendees input and the proof photo upload.


4. **Booking and Cancellation Logic:**
* Log in as **Mario** (`mario@email.com`).
* Go to the profile page. A future booking will be visible.
* The system will automatically calculate whether there are more or less than 24 hours left, showing either the red cancellation button or a warning message.
* Make a new booking and test the asynchronous JavaScript control (AJAX) that dynamically prevents booking more seats than available on the selected date.


5. **Admin Dashboard:**
* Log in as **Admin** (`admin@rabattours.com` / `admin123`) and verify the statistical aggregations.