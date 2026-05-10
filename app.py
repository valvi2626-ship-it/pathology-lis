from flask import session
from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

app.secret_key = 'pathology_secret_key'

DATABASE = 'pathology.db'


def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age TEXT,
        gender TEXT,
        mobile TEXT,
        test_name TEXT,
        amount REAL,
        date TEXT
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        hemoglobin TEXT,
        wbc TEXT,
        platelets TEXT,
        sugar TEXT
    )
    ''')

    conn.commit()
    conn.close()

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == '1234':

            session['user'] = username

            return redirect('/')

        else:
            return 'Invalid Username or Password'

    return render_template('login.html')
@app.route('/')
def index():

    if 'user' not in session:
        return redirect('/login')
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('SELECT * FROM patients ORDER BY id DESC')
    patients = c.fetchall()
    conn.close()

    return render_template('index.html', patients=patients)


@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        mobile = request.form['mobile']
        test_name = request.form['test_name']
        amount = request.form['amount']
        date = datetime.now().strftime('%d-%m-%Y')

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()

        c.execute('''
        INSERT INTO patients
        (name, age, gender, mobile, test_name, amount, date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, age, gender, mobile, test_name, amount, date))

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add_patient.html')


@app.route('/add_result/<int:patient_id>', methods=['GET', 'POST'])
def add_result(patient_id):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute('SELECT * FROM patients WHERE id=?', (patient_id,))
    patient = c.fetchone()

    if request.method == 'POST':
        hemoglobin = request.form['hemoglobin']
        wbc = request.form['wbc']
        platelets = request.form['platelets']
        sugar = request.form['sugar']

        c.execute('''
        INSERT INTO results
        (patient_id, hemoglobin, wbc, platelets, sugar)
        VALUES (?, ?, ?, ?, ?)
        ''', (patient_id, hemoglobin, wbc, platelets, sugar))

        conn.commit()
        conn.close()

        return redirect(f'/report/{patient_id}')

    conn.close()
    return render_template('add_result.html', patient=patient)


@app.route('/report/<int:patient_id>')
def report(patient_id):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute('SELECT * FROM patients WHERE id=?', (patient_id,))
    patient = c.fetchone()

    c.execute('SELECT * FROM results WHERE patient_id=?', (patient_id,))
    result = c.fetchone()

    conn.close()

    return render_template('report.html', patient=patient, result=result)


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')