from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_db, init_db

app = Flask(__name__)
app.secret_key = 'super_secret_cyber_key'

# Initialize the database on startup
init_db()

@app.route('/')
def index():
    db = get_db()
    # Fetch basic counts for the homepage
    users_count = db.execute("SELECT COUNT(*) FROM Users").fetchone()[0]
    platforms_count = db.execute("SELECT COUNT(*) FROM Platforms").fetchone()[0]
    db.close()
    return render_template('index.html', users_count=users_count, platforms_count=platforms_count)

@app.route('/dashboard')
def dashboard():
    db = get_db()
    # Fetch all mappings
    query = """
        SELECT 
            ud.id, u.name as user_name, p.platform_name, 
            d.data_type, d.sensitivity_level, perm.permission_type
        FROM User_Data_Map ud
        JOIN Users u ON ud.user_id = u.user_id
        JOIN Platforms p ON ud.platform_id = p.platform_id
        JOIN Data_Types d ON ud.data_id = d.data_id
        JOIN Permissions perm ON ud.permission_id = perm.permission_id
    """
    mappings = db.execute(query).fetchall()
    
    # Fetch breach logs
    breach_query = """
        SELECT b.breach_id, p.platform_name, b.breach_date, b.severity
        FROM Breach_Logs b
        JOIN Platforms p ON b.platform_id = p.platform_id
        ORDER BY b.breach_date DESC
    """
    breaches = db.execute(breach_query).fetchall()
    
    # Generate Risk Score logic metrics for charting
    # Number of data types per sensitivity
    low_risk = db.execute("SELECT COUNT(*) FROM User_Data_Map ud JOIN Data_Types d ON ud.data_id = d.data_id WHERE d.sensitivity_level='Low'").fetchone()[0]
    med_risk = db.execute("SELECT COUNT(*) FROM User_Data_Map ud JOIN Data_Types d ON ud.data_id = d.data_id WHERE d.sensitivity_level='Medium'").fetchone()[0]
    high_risk = db.execute("SELECT COUNT(*) FROM User_Data_Map ud JOIN Data_Types d ON ud.data_id = d.data_id WHERE d.sensitivity_level='High'").fetchone()[0]
    
    db.close()
    
    risk_data = {'Low': low_risk, 'Medium': med_risk, 'High': high_risk}
    
    return render_template('dashboard.html', mappings=mappings, breaches=breaches, risk_data=risk_data)

@app.route('/add', methods=['GET', 'POST'])
def add_data():
    db = get_db()
    if request.method == 'POST':
        action = request.form.get('action')
        try:
            if action == 'add_user':
                name = request.form.get('name')
                db.execute("INSERT INTO Users (name) VALUES (?)", (name,))
                flash('User added successfully.', 'success')
            
            elif action == 'add_platform':
                platform_name = request.form.get('platform_name')
                db.execute("INSERT INTO Platforms (platform_name) VALUES (?)", (platform_name,))
                flash('Platform added successfully.', 'success')
                
            elif action == 'add_data_type':
                data_type = request.form.get('data_type')
                sensitivity_level = request.form.get('sensitivity_level')
                db.execute("INSERT INTO Data_Types (data_type, sensitivity_level) VALUES (?, ?)", (data_type, sensitivity_level))
                flash('Data Type added successfully.', 'success')
                
            elif action == 'add_mapping':
                user_id = request.form.get('user_id')
                platform_id = request.form.get('platform_id')
                data_id = request.form.get('data_id')
                permission_id = request.form.get('permission_id')
                db.execute("INSERT INTO User_Data_Map (user_id, platform_id, data_id, permission_id) VALUES (?, ?, ?, ?)",
                           (user_id, platform_id, data_id, permission_id))
                flash('Mapping recorded successfully.', 'success')
                
            elif action == 'add_breach':
                platform_id = request.form.get('platform_id')
                breach_date = request.form.get('breach_date')
                severity = request.form.get('severity')
                db.execute("INSERT INTO Breach_Logs (platform_id, breach_date, severity) VALUES (?, ?, ?)",
                           (platform_id, breach_date, severity))
                flash('Breach log recorded.', 'warning')
            
            db.commit()
        except Exception as e:
            db.rollback()
            flash(f'Error occurred: {str(e)}', 'error')
            
        return redirect(url_for('add_data'))
        
    users = db.execute("SELECT * FROM Users").fetchall()
    platforms = db.execute("SELECT * FROM Platforms").fetchall()
    data_types = db.execute("SELECT * FROM Data_Types").fetchall()
    permissions = db.execute("SELECT * FROM Permissions").fetchall()
    db.close()
    
    return render_template('add.html', users=users, platforms=platforms, data_types=data_types, permissions=permissions)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
