from flask import Flask, render_template, request, redirect, url_for, session, flash
import os, json
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import pymysql
import pymysql.cursors

# ── Default Site Config ───────────────────────────────────────────────────────
DEFAULT_SETTINGS = {
    "site_id": "main_config",
    "theme": "light",
    "header_title": {"en": "DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING", "ta": "கணினி அறிவியல் மற்றும் பொறியியல் துறை"},
    "header_subtitle": {"en": "Excellence in Technology", "ta": "தொழில்நுட்பத்தில் சிறந்து விளங்குதல்"},
    "college_name": {"en": "INDIAN INSTITUTE OF TECHNOLOGY NATIONAL (IITN)", "ta": "இந்திய தொழில்நுட்ப நிறுவனம் தேசிய (IITN)"},
    "left_logo": "dept_logo_left.png",
    "right_logo": "dept_logo_right.png",
    "hero_bg": "campus_hero_bg.png",
    "hero_title": {"en": "Welcome to the Department Portal", "ta": "துறை போர்ட்டலுக்கு உங்களை வரவேற்கிறோம்"},
    "hero_description": {"en": "Empowering students through innovation, research, and world-class education.", "ta": "கண்டுபிடிப்பு, ஆராய்ச்சி மற்றும் உலகத்தரம் வாய்ந்த கல்வி மூலம் மாணவர்களுக்கு அதிகாரம் அளித்தல்."},
    "nav_items": [
        {"label": {"en": "HOME",         "ta": "முகப்பு"},        "url": "/"},
        {"label": {"en": "STUDENTS",     "ta": "மாணவர்கள்"},      "url": "/students"},
        {"label": {"en": "FACULTY",      "ta": "ஆசிரியர்கள்"},    "url": "/faculty"},
        {"label": {"en": "ACHIEVEMENTS", "ta": "சாதனைகள்"},       "url": "/achievements"},
        {"label": {"en": "NEWS",         "ta": "செய்திகள்"},       "url": "/news"},
        {"label": {"en": "NOTES",        "ta": "குறிப்புகள்"},     "url": "/notes"},
        {"label": {"en": "CONTACT",      "ta": "தொடர்பு"},         "url": "/contact"}
    ],
    "contact_address": "Department of CSE, IITN Campus, Tech Road, City, State, 100001",
    "contact_phone": "+91 123 456 7890",
    "contact_email": "info@cse.iitn.ac.in",
    "contact_location": "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3504.646765790587!2d77.1821033150805!3d28.5411!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x390d1df69fd23f4b%3A0xe67ca23992039268!2sIIT%20Delhi!5e0!3m2!1sen!2sin!4v1625471410000!5m2!1sen!2sin"
}

app = Flask(__name__)
app.secret_key = 'department_secret_key_2026'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

# Built-in admin (always works)
BUILTIN_ADMIN = {
    'id': 'builtin_admin',
    '_id': 'builtin_admin',
    'name': 'Admin',
    'email': 'admin@dept.com',
    'password': generate_password_hash('Admin@1234'),
    'role': 'admin',
    'approved': True,
    'status': 'approved'
}

# ── MySQL Connection ──────────────────────────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'tiger',
    'db': 'depart',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor,
    'autocommit': True
}


def get_db():
    return pymysql.connect(**DB_CONFIG)

def gen_id():
    return os.urandom(12).hex()

# Normalise MySQL result row to include _id for template compatibility
def norm(row):
    if row and 'id' in row:
        row['_id'] = row['id']
    return row

def norm_list(rows):
    if not rows: return []
    return [norm(r) for r in rows]

# ── Decorators ───────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get('user_role') != role:
                flash('Access denied.', 'danger')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated
    return decorator

# ── Helper: fetch site settings ───────────────────────────────────────────────
def get_site_settings():
    settings = DEFAULT_SETTINGS.copy()
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT config_data FROM settings WHERE site_id='main_config'")
            row = cur.fetchone()
        conn.close()
        if row and row.get('config_data'):
            db_settings = json.loads(row['config_data'])
            settings.update(db_settings)
    except:
        pass
    return settings


# ── Context Processor ────────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    site_settings = get_site_settings()
    lang  = session.get('lang',  'en')
    theme = session.get('theme', site_settings.get('theme', 'light'))

    marquee_text = "Welcome! | Semester Registration Open | News Updates"
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT title FROM news ORDER BY date DESC LIMIT 5")
            recent = cur.fetchall()
        conn.close()
        if recent:
            marquee_text = " | ".join([n['title'] for n in recent])
    except:
        pass

    current_user = None
    if 'user_id' in session:
        uid = session['user_id']
        if uid == 'builtin_admin':
            current_user = BUILTIN_ADMIN
        else:
            try:
                conn = get_db()
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM users WHERE id=%s", (uid,))
                    # Normalise current_user for templates
                    current_user = norm(cur.fetchone())
                conn.close()
            except:
                pass

    return {'marquee_text': marquee_text, 'now': datetime.now(),
            'site': site_settings, 'lang': lang, 'theme': theme, 'user': current_user}


@app.route('/set_lang/<lang>')
def set_lang(lang):
    if lang in ['en', 'ta']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('index'))

@app.route('/set_theme/<theme>')
def set_theme(theme):
    if theme in ['light', 'dark']:
        session['theme'] = theme
    return redirect(request.referrer or url_for('index'))

# ── Public Routes ─────────────────────────────────────────────────────────────
@app.route('/')
def index():
    achievements = []
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM achievements ORDER BY date DESC LIMIT 3")
            achievements = norm_list(cur.fetchall())
        conn.close()
    except:
        pass
    return render_template('index.html', achievements=achievements)

@app.route('/students')
def students():
    students_list = []
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE role='student' AND approved=1")
            students_list = norm_list(cur.fetchall())
        conn.close()
    except:
        pass
    return render_template('students.html', students=students_list)

@app.route('/faculty')
def faculty():
    faculties = []
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE role='faculty' AND approved=1")
            faculties = norm_list(cur.fetchall())
        conn.close()
    except:
        pass
    return render_template('faculty.html', faculties=faculties)

@app.route('/achievements')
def achievements():
    achievements_list = []
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM achievements ORDER BY date DESC")
            achievements_list = norm_list(cur.fetchall())
        conn.close()
    except:
        pass
    return render_template('achievements.html', achievements=achievements_list)

@app.route('/news')
def news():
    news_list = []
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM news ORDER BY date DESC")
            news_list = norm_list(cur.fetchall())
        conn.close()
    except:
        pass
    return render_template('news.html', news=news_list)

@app.route('/notes')
def notes():
    search_query = request.args.get('q', '').strip()
    notes_list = []
    try:
        conn = get_db()
        with conn.cursor() as cur:
            if search_query:
                cur.execute("SELECT * FROM notes WHERE title LIKE %s ORDER BY date DESC", (f'%{search_query}%',))
            else:
                cur.execute("SELECT * FROM notes ORDER BY date DESC")
            notes_list = norm_list(cur.fetchall())
        conn.close()
    except:
        pass
    return render_template('notes.html', notes=notes_list, search_query=search_query)

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ── Auth Routes ───────────────────────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        user = None
        # Check built-in admin
        if email == BUILTIN_ADMIN['email'] and check_password_hash(BUILTIN_ADMIN['password'], password):
            user = BUILTIN_ADMIN
        else:
            try:
                conn = get_db()
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
                    db_user = cur.fetchone()
                conn.close()
                if db_user and check_password_hash(db_user['password'], password):
                    # normalise key so templates use user._id or user.id consistently
                    db_user['_id'] = db_user['id']
                    user = db_user
            except Exception as e:
                flash(f'Database error: {e}', 'danger')
                return redirect(url_for('login'))

        if user:
            login_role = str(request.form.get('login_role', 'student'))
            user_role  = str(user.get('role', 'student'))
            if login_role and user_role != 'admin' and user_role != login_role:
                flash(f"Access Denied: You are registered as a {user_role.capitalize()}.", 'danger')
                return redirect(url_for('login'))

            status = user.get('status', 'approved' if user.get('approved') else 'pending')
            if status == 'rejected':
                flash('Your registration was rejected by the admin.', 'danger')
                return redirect(url_for('login'))
            elif status == 'pending':
                flash('Your account is pending admin approval.', 'warning')
                return redirect(url_for('login'))

            session['user_id']   = str(user.get('id', user.get('_id')))
            session['user_name'] = user['name']
            session['user_role'] = user['role']

            # Log the login session
            if user['role'] != 'admin':
                try:
                    conn = get_db()
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO login_sessions (user_id, ip_address, user_agent) VALUES (%s,%s,%s)",
                            (session['user_id'], request.remote_addr, request.user_agent.string[:500])
                        )
                    conn.close()
                except:
                    pass
                flash(f'Welcome {user["name"]}! You are now logged in.', 'success')
            else:
                flash(f'Welcome back, {user["name"]}!', 'success')

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'faculty':
                return redirect(url_for('faculty_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name       = request.form.get('name', '').strip()
        email      = request.form.get('email', '').strip()
        password   = request.form.get('password', '')
        role       = request.form.get('role', 'student')
        roll_no    = request.form.get('roll_no', '').strip()
        department = request.form.get('department', 'Computer Science').strip()
        year       = request.form.get('year', 'First Year').strip()

        photo_filename = 'default_avatar.png'
        file = request.files.get('photo')
        if file and file.filename != '':
            photo_filename = file.filename
            upload_dir = os.path.join('static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            file.save(os.path.join(upload_dir, photo_filename))

        try:
            conn = get_db()
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM users WHERE email=%s", (email,))
                if cur.fetchone():
                    flash('Email already registered.', 'danger')
                    conn.close()
                    return redirect(url_for('register'))

                uid = gen_id()
                cur.execute("""
                    INSERT INTO users (id, name, email, password, role, roll_no, department, year, photo, approved, status, created_at)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,0,'pending',NOW())
                """, (uid, name, email, generate_password_hash(password), role, roll_no, department, year, photo_filename))
            conn.close()
            flash('Registration submitted. Please await admin approval.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Registration error: {e}', 'danger')
    return render_template('auth/register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# ── Dashboards ────────────────────────────────────────────────────────────────
@app.route('/dashboard/admin')
@login_required
@role_required('admin')
def admin_dashboard():
    pending_users, all_users, all_news = [], [], []
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE approved=0 OR status='pending'")
            pending_users = norm_list(cur.fetchall())
            cur.execute("SELECT * FROM users ORDER BY created_at DESC")
            all_users = norm_list(cur.fetchall())
            cur.execute("SELECT * FROM news ORDER BY date DESC")
            all_news = norm_list(cur.fetchall())
        conn.close()
    except Exception as e:
        flash(f'DB Error: {e}', 'danger')
    return render_template('dashboard/admin.html', pending_users=pending_users,
                           users=all_users, news_list=all_news)

@app.route('/dashboard/faculty')
@login_required
@role_required('faculty')
def faculty_dashboard():
    my_notes, user, faculty_profile = [], {}, {}
    uid = session['user_id']
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM notes WHERE uploaded_by=%s ORDER BY date DESC", (session['user_name'],))
            my_notes = norm_list(cur.fetchall())
            cur.execute("SELECT * FROM users WHERE id=%s", (uid,))
            user = norm(cur.fetchone()) or {}
            cur.execute("SELECT * FROM faculty_profiles WHERE user_id=%s", (uid,))
            faculty_profile = cur.fetchone() or {}
        conn.close()
    except:
        pass
    return render_template('dashboard/faculty.html', notes=my_notes, user=user, faculty_profile=faculty_profile)

@app.route('/dashboard/student')
@login_required
@role_required('student')
def student_dashboard():
    user, profile = {}, {}
    uid = session['user_id']
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE id=%s", (uid,))
            user = norm(cur.fetchone()) or {}
            cur.execute("SELECT * FROM student_profiles WHERE user_id=%s", (uid,))
            profile = cur.fetchone() or {}
        conn.close()
    except:
        pass
    return render_template('dashboard/student.html', user=user, profile=profile)

# ── Profile Updates ───────────────────────────────────────────────────────────
@app.route('/dashboard/student/profile', methods=['POST'])
@login_required
@role_required('student')
def update_student_profile():
    uid = session['user_id']
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE users SET name=%s, roll_no=%s, department=%s, mobile=%s, email=%s, age=%s
                WHERE id=%s
            """, (request.form.get('name'), request.form.get('roll_no'),
                  request.form.get('department'), request.form.get('mobile'),
                  request.form.get('email'), request.form.get('age'), uid))

            cur.execute("SELECT profile_id FROM student_profiles WHERE user_id=%s", (uid,))
            if cur.fetchone():
                cur.execute("""
                    UPDATE student_profiles SET bio=%s, address=%s, skills=%s, github=%s, linkedin=%s, cgpa=%s
                    WHERE user_id=%s
                """, (request.form.get('bio'), request.form.get('address'),
                      request.form.get('skills'), request.form.get('github'),
                      request.form.get('linkedin'), request.form.get('cgpa'), uid))
            else:
                cur.execute("""
                    INSERT INTO student_profiles (user_id, bio, address, skills, github, linkedin, cgpa)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)
                """, (uid, request.form.get('bio'), request.form.get('address'),
                      request.form.get('skills'), request.form.get('github'),
                      request.form.get('linkedin'), request.form.get('cgpa')))
        conn.close()
        session['user_name'] = request.form.get('name')
        flash('Profile updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating profile: {e}', 'danger')
    return redirect(url_for('student_dashboard'))

@app.route('/update_faculty_profile', methods=['POST'])
@login_required
@role_required('faculty')
def update_faculty_profile():
    uid = session['user_id']
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET name=%s, email=%s, age=%s WHERE id=%s",
                        (request.form.get('name'), request.form.get('email'),
                         request.form.get('age'), uid))
            cur.execute("SELECT profile_id FROM faculty_profiles WHERE user_id=%s", (uid,))
            if cur.fetchone():
                cur.execute("""
                    UPDATE faculty_profiles SET faculty_id=%s, faculty_role=%s, specialization=%s, bio=%s, linkedin=%s
                    WHERE user_id=%s
                """, (request.form.get('faculty_id'), request.form.get('faculty_role'),
                      request.form.get('specialization'), request.form.get('bio'),
                      request.form.get('linkedin'), uid))
            else:
                cur.execute("""
                    INSERT INTO faculty_profiles (user_id, faculty_id, faculty_role, specialization, bio, linkedin)
                    VALUES (%s,%s,%s,%s,%s,%s)
                """, (uid, request.form.get('faculty_id'), request.form.get('faculty_role'),
                      request.form.get('specialization'), request.form.get('bio'),
                      request.form.get('linkedin')))
        conn.close()
        session['user_name'] = request.form.get('name')
        flash('Faculty profile updated successfully!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('faculty_dashboard'))

# ── Admin User Actions ────────────────────────────────────────────────────────
@app.route('/admin/approve/<user_id>')
@login_required
@role_required('admin')
def approve_user(user_id):
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET approved=1, status='approved' WHERE id=%s", (user_id,))
            cur.execute("INSERT INTO admin_approvals (user_id, action, admin_id) VALUES (%s,'approved',%s)",
                        (user_id, session['user_id']))
        conn.close()
        flash('User approved successfully.', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject/<user_id>')
@login_required
@role_required('admin')
def reject_user(user_id):
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET approved=0, status='rejected' WHERE id=%s", (user_id,))
            cur.execute("INSERT INTO admin_approvals (user_id, action, admin_id) VALUES (%s,'rejected',%s)",
                        (user_id, session['user_id']))
        conn.close()
        flash('User has been rejected.', 'warning')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete/<user_id>')
@login_required
@role_required('admin')
def delete_user(user_id):
    try:
        conn = get_db()
        with conn.cursor() as cur:
            # student_profiles, faculty_profiles, login_sessions, admin_approvals
            # are all CASCADE deleted due to FOREIGN KEY ON DELETE CASCADE
            cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
        conn.close()
        flash('User and all related records removed permanently.', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

# ── News (Admin) ──────────────────────────────────────────────────────────────
@app.route('/news/add', methods=['POST'])
@login_required
@role_required('admin')
def add_news():
    photo_filename = None
    file = request.files.get('image')
    if file and file.filename != '':
        photo_filename = file.filename
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO news (id,title,content,category,image,date) VALUES (%s,%s,%s,%s,%s,%s)",
                        (gen_id(), request.form.get('title'), request.form.get('content'),
                         request.form.get('category','General'), photo_filename,
                         datetime.now().strftime('%b %d, %Y')))
        conn.close()
        flash('News published!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

@app.route('/news/delete/<news_id>')
@login_required
@role_required('admin')
def delete_news(news_id):
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM news WHERE id=%s", (news_id,))
        conn.close()
        flash('News deleted.', 'warning')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

@app.route('/news/update', methods=['POST'])
@login_required
@role_required('admin')
def update_news():
    news_id = request.form.get('news_id')
    file = request.files.get('image')
    img = None
    if file and file.filename != '':
        img = file.filename
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], img))
    try:
        conn = get_db()
        with conn.cursor() as cur:
            if img:
                cur.execute("UPDATE news SET title=%s,content=%s,category=%s,image=%s WHERE id=%s",
                            (request.form.get('title'), request.form.get('content'),
                             request.form.get('category'), img, news_id))
            else:
                cur.execute("UPDATE news SET title=%s,content=%s,category=%s WHERE id=%s",
                            (request.form.get('title'), request.form.get('content'),
                             request.form.get('category'), news_id))
        conn.close()
        flash('News updated!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

# ── Faculty Notes ─────────────────────────────────────────────────────────────
@app.route('/faculty/upload_note', methods=['POST'])
@login_required
@role_required('faculty')
def upload_note():
    file = request.files.get('file')
    if not file or file.filename == '':
        flash('Please select a file.', 'danger')
        return redirect(url_for('faculty_dashboard'))
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    filename = file.filename
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO notes (id,title,subject,filename,uploaded_by,date) VALUES (%s,%s,%s,%s,%s,NOW())",
                        (gen_id(), request.form.get('title', filename),
                         request.form.get('subject','General'), filename, session['user_name']))
        conn.close()
        flash('Note uploaded!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('faculty_dashboard'))

# ── Achievements ──────────────────────────────────────────────────────────────
@app.route('/achievements/upload', methods=['POST'])
@login_required
def upload_achievement():
    if session.get('user_role') != 'student':
        flash('Only students can upload certificates.', 'danger')
        return redirect(url_for('achievements'))
    file = request.files.get('certificate')
    if not file or file.filename == '':
        flash('Please select a file.', 'danger')
        return redirect(url_for('achievements'))
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    filename = file.filename
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO achievements (id,title,description,image,uploaded_by,date) VALUES (%s,%s,%s,%s,%s,%s)",
                        (gen_id(), request.form.get('title','Student Certificate'),
                         request.form.get('description',''), filename,
                         session['user_name'], datetime.utcnow().strftime('%Y-%m-%d')))
        conn.close()
        flash('Certificate uploaded!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('achievements'))

# ── Admin Site Settings ───────────────────────────────────────────────────────
@app.route('/admin/update_settings', methods=['POST'])
@login_required
@role_required('admin')
def update_settings():
    current_settings = get_site_settings()
    
    new_settings = {
        "header_title": {"en": request.form.get('header_title_en'), "ta": request.form.get('header_title_ta')},
        "header_subtitle": {"en": request.form.get('header_subtitle_en'), "ta": request.form.get('header_subtitle_ta')},
        "college_name": {"en": request.form.get('college_name_en'), "ta": request.form.get('college_name_ta')},
        "hero_title": {"en": request.form.get('hero_title_en'), "ta": request.form.get('hero_title_ta')},
        "hero_description": {"en": request.form.get('hero_description_en'), "ta": request.form.get('hero_description_ta')},
        "contact_address": request.form.get('contact_address'),
        "contact_phone": request.form.get('contact_phone'),
        "contact_email": request.form.get('contact_email'),
        "contact_location": request.form.get('contact_location'),
    }
    
    new_nav = []
    for i in range(10):
        label_en = request.form.get(f'nav_label_en_{i}')
        if label_en:
            new_nav.append({"label": {"en": label_en, "ta": request.form.get(f'nav_label_ta_{i}')}, "url": request.form.get(f'nav_url_{i}')})
    if new_nav:
        new_settings["nav_items"] = new_nav
        
    for field in ['left_logo', 'right_logo', 'hero_bg']:
        f = request.files.get(field)
        if f and f.filename != '':
            f.save(os.path.join('static', 'images', f.filename))
            new_settings[field] = f.filename
        else:
            # Preserve existing if no new file uploaded
            new_settings[field] = current_settings.get(field)

    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO settings (site_id, config_data) VALUES ('main_config',%s) ON DUPLICATE KEY UPDATE config_data=%s",
                        (json.dumps(new_settings), json.dumps(new_settings)))
        conn.close()
        flash('Settings updated!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))


# ── Startup ───────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join('static', 'images'), exist_ok=True)
    app.run(debug=True, port=5000)
