from flask import Flask, render_template, request, redirect
import psycopg2

app = Flask(__name__)

# Database connection
conn = psycopg2.connect("postgresql://lab_user:hiQU64CYGxf9xpOhOPLAZ1pTGPfB3IZu@dpg-d6umd5f5r7bs73ebt30g-a.singapore-postgres.render.com/lab_management_5vym")
cur = conn.cursor()

# 🔐 LOGIN
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == "admin" and request.form['password'] == "1234":
            return redirect('/labs')
        else:
            return "Invalid Login"
    return render_template('login.html')


# 🧱 LABS
@app.route('/labs')
def labs():
    return render_template('labs.html')


# 💻 PCS (with status + student name)
@app.route('/pcs/<lab>')
def pcs(lab):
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
    return render_template('entry.html', lab=lab, pc=pc)


# ➕ ADD RECORD
@app.route('/add', methods=['POST'])
def add_record():
    lab = request.form.get('lab')
    pc = request.form.get('pc')
    student = request.form.get('student')

    if lab and pc and student:
        cur.execute(
            "INSERT INTO lab_records (lab_name, pc_name, student_name) VALUES (%s, %s, %s)",
            (lab, pc, student)
        )
        conn.commit()

    return redirect('/records')


# 🚪 LOGOUT
@app.route('/logout/<int:id>')
def logout(id):
    cur.execute(
        "UPDATE lab_records SET logout_time = CURRENT_TIMESTAMP WHERE id = %s",
        (id,)
    )
    conn.commit()
    return redirect('/records')


# 📊 RECORDS
@app.route('/records')
def records():
    cur.execute("SELECT * FROM lab_records ORDER BY id DESC")
    data = cur.fetchall()
    return render_template('records.html', data=data)


# 📈 DASHBOARD (NEW FEATURE)
@app.route('/dashboard')
def dashboard():
    cur.execute("""
        SELECT lab_name, COUNT(*) 
        FROM lab_records
        WHERE logout_time IS NULL
        GROUP BY lab_name
    """)
    
    data = cur.fetchall()

    return render_template('dashboard.html', data=data)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
