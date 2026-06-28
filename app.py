import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models import User
import users_dao
import tours_dao

app = Flask(__name__)
app.secret_key = 'secret_key_exam_2026'

# --- FLASK-LOGIN ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = "Please log in to view this page."

@login_manager.user_loader
def load_user(user_id):
    user_db = users_dao.get_user_by_id(user_id)
    if user_db:
        return User(
            id=user_db['id'], 
            first_name=user_db['first_name'], 
            last_name=user_db['last_name'], 
            email=user_db['email'], 
            role=user_db['role'],
            languages=user_db['languages'],
            profile_photo=dict(user_db).get('profile_photo')
        )
    return None


# --- AUTHENTICATION ROUTES ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        languages = request.form.getlist('languages')
        languages_str = ", ".join(languages) if role == 'guide' else None

        existing_user = users_dao.get_user_by_email(email)
        if existing_user:
            flash('This email is already registered. Try logging in.', 'danger')
            return redirect(url_for('register'))
        
        hashed_pw = generate_password_hash(password)
        users_dao.create_user(first_name, last_name, email, hashed_pw, role, languages_str)
        
        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user_data = users_dao.get_user_by_email(email)

        if user_data and check_password_hash(user_data['password'], password):
            user = User(user_data['id'], user_data['first_name'], user_data['last_name'], user_data['email'], user_data['role'], user_data['languages'])
            login_user(user)
            flash(f'Welcome, {user.first_name}!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Incorrect email or password.', 'danger')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))


# --- TOURS AND BOOKINGS ROUTES ---

@app.route('/')
def home():
    language_filter = request.args.get('language', '')
    duration_filter = request.args.get('duration', '')
    day_filter = request.args.get('day', '')

    tours = tours_dao.get_filtered_tours(language_filter, duration_filter, day_filter)

    return render_template('index.html', tours=tours, 
                           language_filter=language_filter, 
                           duration_filter=duration_filter, 
                           day_filter=day_filter)

@app.route('/tour/<int:tour_id>')
def tour_detail(tour_id):
    tour = tours_dao.get_tour_details_with_guide(tour_id)
    if tour is None:
        #return "<h1>Error 404: Tour not found</h1>", 404
        return render_template('page_not_found.html'), 404

    schedule = tours_dao.get_tour_schedule(tour_id)
    return render_template('tour_detail.html', tour=tour, schedule=schedule)


@app.route('/api/available_seats/<int:tour_id>')
def api_available_seats(tour_id):
    date_str = request.args.get('date')
    if not date_str:
        return jsonify({'error': 'Missing date'}), 400
        
    tour = tours_dao.get_tour_by_id(tour_id)
    if not tour:
        return jsonify({'error': 'Tour not found'}), 404
        
    current_booked = tours_dao.get_booked_seats_for_date(tour_id, date_str)
    available_seats = tour['max_participants'] - current_booked
    
    return jsonify({
        'available_seats': available_seats, 
        'max_participants': tour['max_participants']
    })

@app.route('/book/<int:tour_id>', methods=['POST'])
@login_required
def book_tour(tour_id):
    if current_user.role != 'participant':
        flash("Only participants can book tours.", "danger")
        return redirect(url_for('tour_detail', tour_id=tour_id))
        
    tour_date = request.form.get('tour_date')
    num_people = int(request.form.get('num_people'))
    
    try:
        date_obj = datetime.strptime(tour_date, '%Y-%m-%d')
        day_name = date_obj.strftime('%A')
    except ValueError:
        flash("Invalid date format.", "danger")
        return redirect(url_for('tour_detail', tour_id=tour_id))

    tour = tours_dao.get_tour_by_id(tour_id)
    
    #OVERLAPPING
    
    new_tour_start_str = tours_dao.get_tour_time_by_day(tour_id, day_name)
    
    if new_tour_start_str:
        fmt = '%H:%M'
        new_start = datetime.strptime(new_tour_start_str, fmt)
        new_end = new_start + timedelta(minutes=tour['duration'])
        existing_reservations = tours_dao.get_participant_reservations_by_date(current_user.id, tour_date)
        
        for res in existing_reservations:
            existing_start_str = tours_dao.get_tour_time_by_day(res['tour_id'], day_name)
            
            if existing_start_str:
                existing_start = datetime.strptime(existing_start_str, fmt)
                existing_end = existing_start + timedelta(minutes=res['duration'])
                
                # check overlap
                if (new_start < existing_end) and (new_end > existing_start):
                    time_start_format = existing_start.strftime('%H:%M')
                    time_end_format = existing_end.strftime('%H:%M')
                    flash(f"Booking failed: Time overlap! You already have a tour scheduled on this day from {time_start_format} to {time_end_format}.", "danger")
                    return redirect(url_for('tour_detail', tour_id=tour_id))
    # end OVERLAPPING

    guests = []
    for i in range(1, num_people): 
        guest_name = request.form.get(f'guest_{i}')
        if guest_name:
            guests.append(guest_name)
    guests_str = ", ".join(guests) if guests else ""
    
    current_booked = tours_dao.get_booked_seats_for_date(tour_id, tour_date)
    
    if current_booked + num_people > tour['max_participants']:
        posti_rimasti = tour['max_participants'] - current_booked
        flash(f"Unable to book for {num_people} people. Only {posti_rimasti} seats left for {tour_date}.", "warning")
        return redirect(url_for('tour_detail', tour_id=tour_id))
        
    tours_dao.create_reservation(tour_id, current_user.id, tour_date, num_people, guests_str)
    
    flash("Booking successful! You can find the summary in your profile.", "success")
    return redirect(url_for('profile'))

@app.route('/profile')
@login_required
def profile():
    if current_user.role == 'guide':
        guide_tours = tours_dao.get_guide_tours(current_user.id)
        reports_db = tours_dao.get_submitted_reports_for_guide(current_user.id)
        submitted_reports = {(r['tour_id'], r['tour_date']) for r in reports_db}
        
        tours_data = []
        today_date = datetime.now().strftime('%Y-%m-%d')
        
        for t in guide_tours:
            reservations = tours_dao.get_reservations_for_tour(t['id'])
            
            date_summary = {}
            for r in reservations:
                date = r['tour_date']
                if date not in date_summary:
                    is_past = date < today_date
                    has_report = (t['id'], date) in submitted_reports
                    date_summary[date] = {'total': 0, 'is_past': is_past, 'has_report': has_report}
                
                date_summary[date]['total'] += r['num_people']
                
            tours_data.append({
                'tour': t,
                'reservations': reservations,
                'date_summary': date_summary
            })
            
        return render_template('guide_profile.html', tours_data=tours_data)

    # Participant Profile
    reservations_raw = tours_dao.get_participant_reservations(current_user.id)
    
    res_list = []
    today = datetime.now()
    for r in reservations_raw:
        res_date = datetime.strptime(r['tour_date'], '%Y-%m-%d')
        can_cancel = (res_date - today) > timedelta(days=1)
        
        res_list.append({
            'id': r['id'],
            'title': r['title'],
            'tour_date': r['tour_date'],
            'meeting_point': r['meeting_point'],
            'num_people': r['num_people'],
            'guests_names': r['guests_names'],
            'can_cancel': can_cancel
        })
        
    return render_template('profile.html', reservations=res_list)


@app.route('/cancel_reservation/<int:res_id>', methods=['POST'])
@login_required
def cancel_reservation(res_id):
    if current_user.role != 'participant':
        return redirect(url_for('home'))
        
    res = tours_dao.get_reservation_by_id_and_participant(res_id, current_user.id)
    
    if res:
        res_date = datetime.strptime(res['tour_date'], '%Y-%m-%d')
        if (res_date - datetime.now()) > timedelta(days=1):
            tours_dao.delete_reservation(res_id)
            flash("The booking has been successfully canceled.", "success")
        else:
            flash("Too late to cancel: less than 24 hours until the tour.", "danger")
            
    return redirect(url_for('profile'))

@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash("Access denied. Admin area only.", "danger")
        return redirect(url_for('home'))
        
    guides_count = users_dao.get_guides_count()
    participants_count = users_dao.get_participants_count()
    tours_count = tours_dao.get_tours_count()
    res_by_lang = tours_dao.get_reservations_by_language()
    
    total_reservations = tours_dao.get_total_reservations() 
    guides_list = users_dao.get_all_guides_with_tours() 
    
    return render_template('admin_dashboard.html', 
                           guides=guides_count, 
                           participants=participants_count, 
                           tours=tours_count, 
                           total_reservations=total_reservations,
                           stats_lang=res_by_lang,
                           guides_list=guides_list)


@app.route('/tour/new', methods=['GET', 'POST'])
@login_required
def create_tour():
    if current_user.role != 'guide':
        flash("Only guides can create tours.", "danger")
        return redirect(url_for('home'))
    
    guide_languages = [l.strip() for l in current_user.languages.split(',')] if current_user.languages else []

    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        meeting_point = request.form.get('meeting_point')
        duration = request.form.get('duration')
        language = request.form.get('language')
        max_participants = request.form.get('max_participants')
        stops = request.form.get('stops')
        
        if len([s for s in stops.split(',') if s.strip()]) < 4:
            flash("You must enter at least 4 stops separated by commas.", "danger")
            return redirect(request.url)

        tour_id = tours_dao.create_tour(title, description, meeting_point, duration, language, max_participants, stops, current_user.id)

        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        for day in days:
            time_val = request.form.get(f'time_{day}')
            if time_val:
                tours_dao.add_tour_schedule(tour_id, day, time_val)
        
        upload_folder = os.path.join(app.root_path, 'static', 'tour_images')
        os.makedirs(upload_folder, exist_ok=True)
        for i in range(5):
            photo = request.files.get(f'photo_{i}')
            if photo and photo.filename:
                filename = f"tour-{tour_id}-photo{i}.jpg"
                photo.save(os.path.join(upload_folder, filename))
        
        flash("Tour created successfully!", "success")
        return redirect(url_for('profile'))

    return render_template('tour_form.html', languages=guide_languages, tour=None, has_reservations=False)

@app.route('/tour/edit/<int:tour_id>', methods=['GET', 'POST'])
@login_required
def edit_tour(tour_id):
    if current_user.role != 'guide':
        return redirect(url_for('home'))
    
    tour = tours_dao.get_tour_by_guide(tour_id, current_user.id)
    if not tour:
        flash("Tour not found or unauthorized.", "danger")
        return redirect(url_for('profile'))
    
    has_reservations = tours_dao.count_reservations_for_tour(tour_id) > 0
    guide_languages = [l.strip() for l in current_user.languages.split(',')] if current_user.languages else []

    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        stops = request.form.get('stops')

        if len([s for s in stops.split(',') if s.strip()]) < 4:
            flash("You must enter at least 4 stops separated by commas.", "danger")
            return redirect(request.url)

        if has_reservations:
            tours_dao.update_tour_partial(tour_id, title, description, stops)
            flash("Information updated. Some fields were locked because there are already bookings.", "info")
        else:
            meeting_point = request.form.get('meeting_point')
            duration = request.form.get('duration')
            language = request.form.get('language')
            max_participants = request.form.get('max_participants')
            
            tours_dao.update_tour_full(tour_id, title, description, meeting_point, duration, language, max_participants, stops)

            tours_dao.delete_tour_schedule(tour_id)
            days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            for day in days:
                time_val = request.form.get(f'time_{day}')
                if time_val:
                    tours_dao.add_tour_schedule(tour_id, day, time_val)
                    
            flash("Tour updated successfully!", "success")

        upload_folder = os.path.join(app.root_path, 'static', 'tour_images')
        for i in range(5):
            photo = request.files.get(f'photo_{i}')
            if photo and photo.filename:
                filename = f"tour-{tour_id}-photo{i}.jpg"
                photo.save(os.path.join(upload_folder, filename))

        return redirect(url_for('profile'))

    schedule_raw = tours_dao.get_tour_schedule(tour_id)
    schedule = {s['day_of_week']: s['start_time'] for s in schedule_raw}

    return render_template('tour_form.html', tour=tour, schedule=schedule, languages=guide_languages, has_reservations=has_reservations)


@app.route('/report/<int:tour_id>/<date>', methods=['GET', 'POST'])
@login_required
def submit_report(tour_id, date):
    if current_user.role != 'guide':
        return redirect(url_for('home'))
        
    tour = tours_dao.get_tour_by_guide(tour_id, current_user.id)
    if not tour:
        flash("Access denied.", "danger")
        return redirect(url_for('profile'))
        
    if tours_dao.check_report_exists(tour_id, date):
        flash("You have already submitted the report for this date.", "info")
        return redirect(url_for('profile'))
        
    if request.method == 'POST':
        actual_participants = request.form.get('actual_participants')
        photo = request.files.get('proof_photo')
        
        if photo and photo.filename:
            upload_folder = os.path.join(app.root_path, 'static', 'report_images')
            os.makedirs(upload_folder, exist_ok=True)
            filename = f"report-{tour_id}-{date}.jpg"
            photo.save(os.path.join(upload_folder, filename))
            
            tours_dao.create_report(tour_id, date, actual_participants, filename)
            
            flash("Report submitted successfully! Great job.", "success")
            return redirect(url_for('profile'))
        else:
            flash("You must upload a photo as proof of the tour.", "danger")
            
    return render_template('report_form.html', tour=tour, date=date)





# user image 

@app.route('/upload_profile_photo', methods=['POST'])
@login_required
def upload_profile_photo():
    if 'profile_photo' not in request.files:
        flash("No file part", "danger")
        return redirect(url_for('profile'))
        
    file = request.files['profile_photo']
    if file.filename == '':
        flash("No selected file", "warning")
        return redirect(url_for('profile'))
        
    if file:
        upload_folder = os.path.join(app.root_path, 'static', 'profile_images')
        os.makedirs(upload_folder, exist_ok=True)
        
        filename = secure_filename(f"user_{current_user.id}_{file.filename}")
        file.save(os.path.join(upload_folder, filename))
 
        users_dao.update_profile_photo(current_user.id, filename)
        flash("Profile photo updated successfully!", "success")
        
    return redirect(url_for('profile'))

@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    
    if first_name and last_name:
        users_dao.update_user_profile(current_user.id, first_name, last_name)
        flash("Profile information updated successfully!", "success")
    else:
        flash("First name and last name cannot be empty.", "danger")
        
    return redirect(url_for('profile'))


# --- static pages and errors ---

@app.errorhandler(404)
def page_not_found(e):
    return render_template('page_not_found.html'), 404

@app.route('/faq')
def faq():
    return render_template('faq.html')

@app.route('/contatti', methods=['GET', 'POST'])
def contacts():
    if request.method == 'POST':
        nome = request.form.get('nome')
        flash(f"Thank you {nome}! Your message has been successfully sent. We will reply as soon as possible.", "success")
        return redirect(url_for('contacts'))
    return render_template('contacts.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

if __name__ == '__main__':
    app.run(debug=True)