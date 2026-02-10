from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
import os

app = Flask(__name__)

# CONFIGURATION
# Get the directory where this specific app.py file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Set database path relative to this directory
DB_PATH = os.path.join(BASE_DIR, 'users.db')
# Set upload folder relative to this directory
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# DATABASE SETUP
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Create table with all required fields
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, password TEXT, firstname TEXT, lastname TEXT, email TEXT, address TEXT)''')
    conn.commit()
    conn.close()

# Initialize DB immediately
init_db()

@app.route('/')
def index():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    try:
        username = request.form['username']
        password = request.form['password']
        firstname = request.form['firstname']
        lastname = request.form['lastname']
        email = request.form['email']
        address = request.form['address']
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password, firstname, lastname, email, address) VALUES (?, ?, ?, ?, ?, ?)",
                  (username, password, firstname, lastname, email, address))
        conn.commit()
        conn.close()
        return redirect(url_for('profile', username=username))
    except sqlite3.IntegrityError:
        return "Error: Username already exists. <a href='/'>Try again</a>"
    except Exception as e:
        return f"An error occurred: {e}"

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            return redirect(url_for('profile', username=username))
        else:
            return "Invalid credentials. <a href='/login'>Try again</a>"
    return render_template('login.html')

@app.route('/profile/<username>', methods=['GET', 'POST'])
def profile(username):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()

    if not user:
        return "User not found!"

    word_count = None
    
    # Handle File Upload
    if request.method == 'POST':
        if 'limerick' not in request.files:
            return redirect(request.url)
        
        file = request.files['limerick']
        
        if file.filename == '':
            return redirect(request.url)

        if file:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)
            
            # Count words
            try:
                with open(filepath, 'r') as f:
                    content = f.read()
                    word_count = len(content.split())
            except Exception as e:
                return f"Error reading file: {e}"

    return render_template('profile.html', user=user, word_count=word_count)

@app.route('/download/<filename>')
def download_file(filename):
    try:
        return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename), as_attachment=True)
    except FileNotFoundError:
        return "File not found!"

if __name__ == '__main__':
    # debug=True allows you to see errors in the browser and auto-reloads when you change code
    app.run(debug=True)