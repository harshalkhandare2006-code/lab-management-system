from flask import Flask, render_template, request, redirect, session
import psycopg2

app = Flask(__name__)
app.secret_key = "secret123"  # 🔐 session security

# Database connection
conn = psycopg2.connect("postgresql://lab_user:hiQU64CYGxf9xpOhOPLAZ1pTGPfB3IZu@dpg-d6umd5f5r7bs73ebt30g-a.singapore-postgres.render.com/lab_management_5vym")
cur = conn.cursor()


# 🔐 LOGIN
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == "admin" and request.form['password'] == "1234":
            session['user'] = "admin"
            return redirect('/labs')
        else:
            return "Invalid Login"
    return render_template('login.html')


# 🚪 LOGOUT USER (session logout)
@app.route('/logout_user')
def logout_user():
    session.pop('user', None)
    return redirect('/')


# 🧱 LABS
@app.route('/labs')
def labs():
    if 'user' not in session:
        return redirect('/')
    return render_template('labs.html')


# 💻 PCS
@app.route('/pcs/<lab>')
def pcs(lab):
    if 'user' not in session:
        return redirect('/')

    cur.execute("""
        SELECT pc_name, student_name 
        FROM lab_records
        WHERE lab_name = %s AND logout_time IS NULL
    """, (lab,))
    
    data = cur.fetchall()
    occupied = {row[0]: row[1] for row in data}

    return render_template('pcs.html', lab=lab, occupied=occupied)


# 📝 ENTRY
@app.route('/entry/<lab>/<pc>')
def entry(lab, pc):
    if 'user' not in session:
        return redirect('/')
    return render_template('entry.html', lab=lab, pc=pc)


# ➕ ADD RECORD
@app.route('/add', methods=['POST'])
def add_record():
    if 'user' not in session:
        return redirect('/')

    lab = request.form.get('lab')
    pc = request.form.get('pc')
    student = request.form.get('student')
    roll = request.form.get('roll')

    if lab and pc and student and roll:

        # 🔒 Prevent duplicate login
        cur.execute(
            "SELECT * FROM lab_records WHERE student_roll = %s AND logout_time IS NULL",
            (roll,)
        )
        existing = cur.fetchone()

        if existing:
            return "❌ Student already logged in on another PC!"

        cur.execute(
            "INSERT INTO lab_records (lab_name, pc_name, student_name, student_roll) VALUES (%s, %s, %s, %s)",
            (lab, pc, student, roll)
        )
        conn.commit()

    return redirect('/records')


# 🚪 LOGOUT PC
@app.route('/logout/<int:id>')
def logout(id):
    if 'user' not in session:
        return redirect('/')

    cur.execute(
        "UPDATE lab_records SET logout_time = CURRENT_TIMESTAMP WHERE id = %s",
        (id,)
    )
    conn.commit()
    return redirect('/records')


# 📊 RECORDS
@app.route('/records')
def records():
    if 'user' not in session:
        return redirect('/')

    cur.execute("SELECT * FROM lab_records ORDER BY id DESC")
    data = cur.fetchall()
    return render_template('records.html', data=data)


# 📈 DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')

    # Total active users
    cur.execute("""
        SELECT COUNT(*) FROM lab_records
        WHERE logout_time IS NULL
    """)
    total_active = cur.fetchone()[0]

    # Lab-wise usage
    cur.execute("""
        SELECT lab_name, COUNT(*) 
        FROM lab_records
        WHERE logout_time IS NULL
        GROUP BY lab_name
        ORDER BY lab_name
    """)
    lab_data = cur.fetchall()

    return render_template('dashboard.html', total=total_active, labs=lab_data)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
