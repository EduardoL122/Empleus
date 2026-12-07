from flask import Flask, render_template, request, redirect, url_for, flash, session, g, abort
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import os
import sqlite3
from pathlib import Path

from agents.profile_analyzer import ProfileAnalyzerAgent
from agents.talent_matcher import TalentMatchingAgent

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / 'empleus.db'
app = Flask(__name__)
app.secret_key = os.environ.get('EMPLEUS_SECRET_KEY', 'empleus-demo-local-key')

ROLES = {'admin': 'Administrador', 'candidato': 'Candidato', 'empleador': 'Empleador'}


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT NOT NULL,
            modality TEXT NOT NULL,
            description TEXT NOT NULL,
            skills TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            skills TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            offer_id INTEGER NOT NULL,
            candidate_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(offer_id, candidate_id),
            FOREIGN KEY(offer_id) REFERENCES offers(id),
            FOREIGN KEY(candidate_id) REFERENCES candidates(id)
        );
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','candidato','empleador')),
            candidate_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(candidate_id) REFERENCES candidates(id)
        );
        ''')
        # Migración para bases creadas antes del login: las ofertas ahora tienen dueño.
        cols = [r['name'] for r in db.execute('PRAGMA table_info(offers)')]
        if 'owner_id' not in cols:
            db.execute('ALTER TABLE offers ADD COLUMN owner_id INTEGER')
        if db.execute('SELECT COUNT(*) FROM offers').fetchone()[0] == 0:
            db.executemany('INSERT INTO offers(title,company,location,modality,description,skills) VALUES(?,?,?,?,?,?)', [
                ('Desarrollador Python Junior', 'NubeLab', 'Barranquilla, Colombia', 'Híbrido', 'Apoyar el desarrollo de aplicaciones web, mantenimiento de APIs y pruebas de software.', 'Python, Flask, SQL, Git'),
                ('Analista de datos', 'Datos del Caribe', 'Remoto', 'Remoto', 'Preparar reportes, limpiar datos y apoyar la construcción de indicadores para equipos de negocio.', 'Excel, SQL, Python, Power BI'),
                ('Desarrollador Frontend', 'Pixel Norte', 'Barranquilla, Colombia', 'Presencial', 'Construir interfaces web accesibles y colaborar con el equipo de producto.', 'HTML, CSS, JavaScript, React')
            ])
        if db.execute('SELECT COUNT(*) FROM candidates').fetchone()[0] == 0:
            db.executemany('INSERT INTO candidates(name,email,skills) VALUES(?,?,?)', [
                ('Camila Rojas', 'camila.demo@example.com', 'Python, SQL, Flask, Git'),
                ('Andrés Pérez', 'andres.demo@example.com', 'HTML, CSS, JavaScript, React')
            ])
        seed_demo_users(db)


def seed_demo_users(db):
    """Crea tres cuentas de demostración (una por rol) si aún no hay usuarios."""
    if db.execute('SELECT COUNT(*) FROM users').fetchone()[0] > 0:
        return
    camila = db.execute("SELECT id FROM candidates WHERE email='camila.demo@example.com'").fetchone()
    demo = [
        ('Administrador Empleus', 'admin@empleus.demo', 'Admin123*', 'admin', None),
        ('Empleador Demo', 'empleador@empleus.demo', 'Empleador123*', 'empleador', None),
        ('Camila Rojas', 'camila.demo@example.com', 'Candidato123*', 'candidato', camila['id'] if camila else None),
    ]
    for name, email, pwd, role, cid in demo:
        db.execute('INSERT INTO users(name,email,password_hash,role,candidate_id) VALUES(?,?,?,?,?)',
                   (name, email, generate_password_hash(pwd), role, cid))
    # Las ofertas de ejemplo pasan a ser del empleador demo.
    owner = db.execute("SELECT id FROM users WHERE role='empleador'").fetchone()
    db.execute('UPDATE offers SET owner_id=? WHERE owner_id IS NULL', (owner['id'],))


# ---------- Autenticación y roles ----------
@app.before_request
def load_user():
    g.user = None
    uid = session.get('user_id')
    if uid:
        with connect() as db:
            g.user = db.execute('SELECT * FROM users WHERE id=?', (uid,)).fetchone()
        if g.user is None:
            session.clear()


@app.context_processor
def inject_globals():
    return {'current_user': g.get('user'), 'ROLES': ROLES}


def login_required(*roles):
    """Exige sesión iniciada y, si se indican roles, que el usuario tenga alguno de ellos."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                flash('Inicia sesión para continuar.', 'error')
                return redirect(url_for('login', next=request.path))
            if roles and g.user['role'] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def home_for(user):
    return url_for({'admin': 'admin_panel', 'empleador': 'employer_panel', 'candidato': 'candidate_panel'}[user['role']])


def safe_next(target):
    return target if target and target.startswith('/') and not target.startswith('//') else None


@app.errorhandler(403)
def forbidden(_):
    flash('No tienes permiso para entrar a esa sección.', 'error')
    return redirect(home_for(g.user) if g.user else url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if g.user:
        return redirect(home_for(g.user))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        with connect() as db:
            user = db.execute('SELECT * FROM users WHERE lower(email)=?', (email,)).fetchone()
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            flash(f"Bienvenido, {user['name']}.", 'success')
            return redirect(safe_next(request.args.get('next')) or home_for(user))
        flash('Correo o contraseña incorrectos.', 'error')
    return render_template('login.html')


@app.route('/registro', methods=['GET', 'POST'])
def register():
    if g.user:
        return redirect(home_for(g.user))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role', '')
        skills = request.form.get('skills', '').strip()
        if role not in ('candidato', 'empleador'):  # el rol admin nunca se auto-asigna
            flash('Elige si eres candidato o empleador.', 'error')
        elif not all([name, email, password]) or (role == 'candidato' and not skills):
            flash('Completa todos los campos.', 'error')
        elif len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
        else:
            try:
                with connect() as db:
                    cid = None
                    if role == 'candidato':
                        cid = db.execute('INSERT INTO candidates(name,email,skills) VALUES(?,?,?)',
                                         (name, email, skills)).lastrowid
                    db.execute('INSERT INTO users(name,email,password_hash,role,candidate_id) VALUES(?,?,?,?,?)',
                               (name, email, generate_password_hash(password), role, cid))
                flash('Cuenta creada. Ya puedes iniciar sesión.', 'success')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash('Ya existe una cuenta con ese correo.', 'error')
    return render_template('register.html')


@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash('Sesión cerrada.', 'success')
    return redirect(url_for('login'))


# ---------- Paneles por rol ----------
@app.route('/admin')
@login_required('admin')
def admin_panel():
    with connect() as db:
        users = db.execute('SELECT * FROM users ORDER BY role, name').fetchall()
        offers = db.execute('''SELECT o.*, u.name AS owner_name FROM offers o
            LEFT JOIN users u ON u.id=o.owner_id ORDER BY o.id DESC''').fetchall()
        counts = {r['role']: r['n'] for r in db.execute('SELECT role, COUNT(*) n FROM users GROUP BY role')}
    return render_template('admin.html', users=users, offers=offers, counts=counts)


@app.route('/admin/usuarios/<int:user_id>/rol', methods=['POST'])
@login_required('admin')
def admin_change_role(user_id):
    role = request.form.get('role', '')
    if role not in ROLES:
        flash('Rol no válido.', 'error')
    elif user_id == g.user['id']:
        flash('No puedes cambiar tu propio rol.', 'error')
    else:
        with connect() as db:
            db.execute('UPDATE users SET role=? WHERE id=?', (role, user_id))
        flash('Rol actualizado.', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/admin/usuarios/<int:user_id>/eliminar', methods=['POST'])
@login_required('admin')
def admin_delete_user(user_id):
    if user_id == g.user['id']:
        flash('No puedes eliminar tu propia cuenta.', 'error')
    else:
        with connect() as db:
            db.execute('DELETE FROM users WHERE id=?', (user_id,))
        flash('Usuario eliminado.', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/ofertas/<int:offer_id>/eliminar', methods=['POST'])
@login_required('admin', 'empleador')
def delete_offer(offer_id):
    with connect() as db:
        offer = db.execute('SELECT * FROM offers WHERE id=?', (offer_id,)).fetchone()
        if not offer:
            flash('No encontramos esa oferta.', 'error')
        elif g.user['role'] != 'admin' and offer['owner_id'] != g.user['id']:
            abort(403)
        else:
            db.execute('DELETE FROM applications WHERE offer_id=?', (offer_id,))
            db.execute('DELETE FROM offers WHERE id=?', (offer_id,))
            flash('Oferta eliminada.', 'success')
    return redirect(url_for('admin_panel' if g.user['role'] == 'admin' else 'employer_panel'))


@app.route('/empleador')
@login_required('empleador')
def employer_panel():
    with connect() as db:
        offers = db.execute('''SELECT o.*, (SELECT COUNT(*) FROM applications a WHERE a.offer_id=o.id) AS applicants
            FROM offers o WHERE o.owner_id=? ORDER BY o.id DESC''', (g.user['id'],)).fetchall()
        applicants = db.execute('''SELECT c.name, c.email, c.skills, o.title, a.created_at FROM applications a
            JOIN offers o ON o.id=a.offer_id JOIN candidates c ON c.id=a.candidate_id
            WHERE o.owner_id=? ORDER BY a.id DESC LIMIT 10''', (g.user['id'],)).fetchall()
    return render_template('employer.html', offers=offers, applicants=applicants)


@app.route('/candidato')
@login_required('candidato')
def candidate_panel():
    with connect() as db:
        candidate = db.execute('SELECT * FROM candidates WHERE id=?', (g.user['candidate_id'],)).fetchone()
        my_apps = db.execute('''SELECT o.id, o.title, o.company, a.created_at FROM applications a
            JOIN offers o ON o.id=a.offer_id WHERE a.candidate_id=? ORDER BY a.id DESC''',
                             (g.user['candidate_id'],)).fetchall()
    return render_template('candidate_panel.html', candidate=candidate, my_apps=my_apps)


@app.route('/candidato/habilidades', methods=['POST'])
@login_required('candidato')
def update_my_skills():
    skills = request.form.get('skills', '').strip()
    if not skills:
        flash('Escribe al menos una habilidad.', 'error')
    else:
        with connect() as db:
            db.execute('UPDATE candidates SET skills=? WHERE id=?', (skills, g.user['candidate_id']))
        flash('Habilidades actualizadas.', 'success')
    return redirect(url_for('candidate_panel'))


# Instancias de los dos agentes de Empleus AI.
profile_agent = ProfileAnalyzerAgent()
matching_agent = TalentMatchingAgent()


@app.route('/')
@login_required()
def dashboard():
    with connect() as db:
        offers = db.execute('SELECT * FROM offers ORDER BY id DESC').fetchall()
        candidates_count = db.execute('SELECT COUNT(*) FROM candidates').fetchone()[0]
        applications_count = db.execute('SELECT COUNT(*) FROM applications').fetchone()[0]
        recent = db.execute('''SELECT a.id, c.name, o.title, a.created_at FROM applications a
            JOIN candidates c ON c.id=a.candidate_id JOIN offers o ON o.id=a.offer_id
            ORDER BY a.id DESC LIMIT 5''').fetchall()
    return render_template('dashboard.html', offers=offers, candidates_count=candidates_count,
                           applications_count=applications_count, recent=recent)


@app.route('/ofertas/nueva', methods=['POST'])
@login_required('empleador', 'admin')
def create_offer():
    fields = ['title', 'company', 'location', 'modality', 'description', 'skills']
    values = [request.form.get(f, '').strip() for f in fields]
    if not all(values):
        flash('Completa todos los campos para publicar la oferta.', 'error')
        return redirect(url_for('dashboard'))
    with connect() as db:
        db.execute('INSERT INTO offers(title,company,location,modality,description,skills,owner_id) VALUES(?,?,?,?,?,?,?)',
                   values + [g.user['id']])
    flash('Oferta publicada correctamente.', 'success')
    return redirect(url_for('dashboard'))


@app.route('/ofertas/<int:offer_id>')
@login_required()
def offer_detail(offer_id):
    with connect() as db:
        offer = db.execute('SELECT * FROM offers WHERE id=?', (offer_id,)).fetchone()
        if not offer:
            flash('No encontramos esa oferta.', 'error')
            return redirect(url_for('dashboard'))
        can_manage = g.user['role'] == 'admin' or offer['owner_id'] == g.user['id']
        matches, applications, already_applied = [], [], False
        if can_manage:
            candidates = db.execute('SELECT * FROM candidates').fetchall()
            applications = db.execute('''SELECT c.name,c.email,a.created_at FROM applications a
                JOIN candidates c ON c.id=a.candidate_id WHERE a.offer_id=? ORDER BY a.id DESC''', (offer_id,)).fetchall()
            matches = matching_agent.match(offer, candidates)
        elif g.user['role'] == 'candidato':
            me = db.execute('SELECT * FROM candidates WHERE id=?', (g.user['candidate_id'],)).fetchall()
            matches = matching_agent.match(offer, me)
            already_applied = db.execute('SELECT 1 FROM applications WHERE offer_id=? AND candidate_id=?',
                                         (offer_id, g.user['candidate_id'])).fetchone() is not None
    return render_template('offer.html', offer=offer, matches=matches, applications=applications,
                           can_manage=can_manage, already_applied=already_applied)


@app.route('/ofertas/<int:offer_id>/postular', methods=['POST'])
@login_required('candidato')
def apply(offer_id):
    candidate_id = g.user['candidate_id']  # un candidato solo puede postularse como él mismo
    with connect() as db:
        exists = db.execute('SELECT id FROM offers WHERE id=?', (offer_id,)).fetchone()
        candidate = db.execute('SELECT id FROM candidates WHERE id=?', (candidate_id,)).fetchone()
        if not exists or not candidate:
            flash('No se pudo registrar la postulación.', 'error')
        else:
            try:
                db.execute('INSERT INTO applications(offer_id,candidate_id) VALUES(?,?)', (offer_id, candidate_id))
                flash('Postulación registrada para la demostración.', 'success')
            except sqlite3.IntegrityError:
                flash('Este candidato ya se postuló a esta oferta.', 'error')
    return redirect(url_for('offer_detail', offer_id=offer_id))


@app.route('/candidatos')
@login_required('admin', 'empleador')
def candidates_page():
    with connect() as db:
        candidates = db.execute('SELECT * FROM candidates ORDER BY name').fetchall()
    return render_template('candidates.html', candidates=candidates)


@app.route('/candidatos/<int:candidate_id>/analisis')
@login_required()
def candidate_analysis(candidate_id):
    if g.user['role'] == 'candidato' and g.user['candidate_id'] != candidate_id:
        abort(403)
    with connect() as db:
        candidate = db.execute('SELECT * FROM candidates WHERE id=?', (candidate_id,)).fetchone()
        offers = db.execute('SELECT * FROM offers ORDER BY id DESC').fetchall()
    if not candidate:
        flash('No encontramos ese candidato.', 'error')
        return redirect(url_for('candidates_page'))
    analysis = profile_agent.analyze(candidate, offers)
    return render_template('profile_analysis.html', analysis=analysis)


@app.route('/candidatos/nuevo', methods=['POST'])
@login_required('admin')
def create_candidate():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    skills = request.form.get('skills', '').strip()
    if not all([name, email, skills]):
        flash('Completa todos los campos del candidato.', 'error')
    else:
        with connect() as db:
            db.execute('INSERT INTO candidates(name,email,skills) VALUES(?,?,?)', (name,email,skills))
        flash('Candidato registrado correctamente.', 'success')
    return redirect(url_for('candidates_page'))


@app.route('/salud')
def health():
    return {'status': 'ok', 'app': 'Empleus AI demo', 'database': 'SQLite'}


init_db()
if __name__ == '__main__':
    app.run(debug=True, port=5000)
