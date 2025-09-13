from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'
DB_NAME = 'finance_quiz.db'

# Step 2A: Database Setup
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            points INTEGER DEFAULT 0
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            answer TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Step 2B: Routes

@app.route('/')
def index():
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect(DB_NAME)
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
            conn.commit()
            flash('Registration successful. Please log in.')
            return redirect('/login')
        except:
            flash('Username already exists.')
        conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect(DB_NAME)
        user = conn.execute('SELECT * FROM users WHERE username=? AND password=?', (username, password)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/quiz')
        else:
            flash('Invalid credentials.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    if 'user_id' not in session:
        return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    question = conn.execute('SELECT * FROM questions ORDER BY RANDOM() LIMIT 1').fetchone()
    conn.close()
    if not question:
        return 'No questions found. Ask admin to add questions.'
    feedback = None
    if request.method == 'POST':
        selected = request.form['option']
        if selected == question[6]:  # answer is column 6 (0-indexed)
            conn = sqlite3.connect(DB_NAME)
            conn.execute('UPDATE users SET points = points + 10 WHERE id=?', (session['user_id'],))
            conn.commit()
            conn.close()
            feedback = 'Correct! +10 points.'
        else:
            feedback = f'Wrong. Correct answer: {question[6]}'
    return render_template('quiz.html', question=question, feedback=feedback)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    user = conn.execute('SELECT * FROM users WHERE id=?', (session['user_id'],)).fetchone()
    leaderboard = conn.execute('SELECT username, points FROM users ORDER BY points DESC LIMIT 10').fetchall()
    conn.close()
    return render_template('dashboard.html', user=user, leaderboard=leaderboard)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        question = request.form['question']
        a = request.form['option_a']
        b = request.form['option_b']
        c = request.form['option_c']
        d = request.form['option_d']
        ans = request.form['answer']
        conn = sqlite3.connect(DB_NAME)
        conn.execute('INSERT INTO questions (question, option_a, option_b, option_c, option_d, answer) VALUES (?, ?, ?, ?, ?, ?)',
                     (question, a, b, c, d, ans))
        conn.commit()
        conn.close()
        flash('Question added!')
    return render_template('admin.html')
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
