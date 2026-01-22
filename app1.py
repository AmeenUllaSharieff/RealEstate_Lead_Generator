from flask import Flask,Response, render_template, request, jsonify, redirect, url_for, send_file

import sqlite3
import pandas as pd

import csv

import io

app = Flask(__name__)

# 🔸 Create DB and table if it doesn't exist
def init_db():
    conn = sqlite3.connect('leads.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS leads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    phone TEXT,
                    email TEXT,
                    city TEXT,
                    interest TEXT
                )''')
    conn.commit()
    conn.close()

# 🔹 Home route with lead form
@app.route('/')
def index():
    return render_template('index.html')

'''# 🔹 Handle form submission
@app.route('/predict', methods=['POST'])
def predict():
    name = request.form['name']
    phone = request.form['phone']
    email = request.form['email']
    city = request.form['city']
    interest = request.form['interest']

    conn = sqlite3.connect('leads.db')
    c = conn.cursor()
    c.execute("INSERT INTO leads (name, phone, email, city, interest) VALUES (?, ?, ?, ?, ?)",
              (name, phone, email, city, interest))
    conn.commit()
    conn.close()

    return redirect('/thankyou')'''
    
@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        city = request.form['city']
        interest = request.form['interest']

        conn = sqlite3.connect('leads.db')
        cursor = conn.cursor()

        # ✅ Check if email already exists
        cursor.execute("SELECT * FROM leads WHERE email = ?", (email,))
        existing_lead = cursor.fetchone()

        if existing_lead:
            conn.close()
            return "This lead already exists. <a href='/'>Go Back</a>"

        # ⬇️ If not, insert it
        cursor.execute("INSERT INTO leads (name, phone, email, city, interest) VALUES (?, ?, ?, ?, ?)",
                       (name, phone, email, city, interest))
        conn.commit()
        conn.close()
        
        
        
        
            # ✅ Email Notification
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart

    sender_email = "sharieffameen9@gmail.com"
    receiver_email = "chiranthgowdru667@gmail.com"  # Send to yourself or teammate
    app_password = "msuu oejl zbzk wtyj"  # Use 16-character App Password

    subject = "🆕 New Real Estate Lead Submitted"
    body = f"""
    New lead received:

    Name: {name}
    Phone: {phone}
    Email: {email}
    City: {city}
    Interest: {interest}
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(msg)
        
        return redirect('/thankyou')
        
        server.quit()
        print("✅ Email sent successfully!")
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        
        
        

    return render_template('index.html')
        
     

    
    
    
    

# 🔹 Thank you page
@app.route('/thankyou')
def thank_you():
    return render_template('thankyou.html')


'''
@app.route('/admin')
def admin():
    secret_key = request.args.get('key')

    if secret_key != "secret123":
        return "<h3>Access Denied 🚫 – Invalid Admin Key</h3>"

    conn = sqlite3.connect('leads.db')
    c = conn.cursor()
    c.execute("SELECT * FROM leads")
    leads = c.fetchall()
    conn.close()
    return render_template('admin.html', leads=leads)'''
    
    
    
@app.route('/admin')
def admin():
    key = request.args.get('key')
    if key != 'secret123':
        return "Unauthorized access"

    search = request.args.get('search', '').lower()

    conn = sqlite3.connect('leads.db')
    cursor = conn.cursor()

    if search:
        cursor.execute("""
            SELECT * FROM leads
            WHERE LOWER(name) LIKE ? OR LOWER(city) LIKE ? OR LOWER(interest) LIKE ?
        """, (f'%{search}%', f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("SELECT * FROM leads")

    leads = cursor.fetchall()
    conn.close()

    return render_template('admin.html', leads=leads, search=search)


# 🔐 Admin login form (GET/POST)
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        entered_key = request.form['secret_key']
        return redirect(f'/admin?key={entered_key}')
    return render_template('admin_login.html')


@app.route('/delete-lead/<int:lead_id>', methods=['POST'])
def delete_lead(lead_id):
    conn = sqlite3.connect('leads.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    conn.commit()
    conn.close()
    return redirect('/admin?key=secret123')


@app.route('/export_leads')
def export_leads():
    # Connect to the SQLite database
    conn = sqlite3.connect('leads.db')
    cursor = conn.cursor()
    
    # Query all leads
    cursor.execute('SELECT * FROM leads')
    leads = cursor.fetchall()
    
    # Create an in-memory output file for the CSV data
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write the header
    writer.writerow([i[0] for i in cursor.description])
    
    # Write the data
    writer.writerows(leads)
    
    # Seek to the beginning of the StringIO object
    output.seek(0)
    
    # Create a response with the CSV data
    response = Response(output.getvalue(), content_type='text/csv')
    response.headers["Content-Disposition"] = "attachment; filename=leads.csv"
    
    return response

@app.route("/get")
def get_chat_response():
    msg = request.args.get("msg")
    return jsonify({"response": get_bot_response(msg)})

def get_bot_response(user_input):
    user_input = user_input.lower()
    if "hello" in user_input or "hi" in user_input:
        return "Hello! How can I help you with real estate today?"
    elif "properties" in user_input:
        return '''What kind of properties are you looking for
                plot
                residental flat
                commercial space?'''
    elif "plot" in user_input:
        return "Perfect!Your query have been recorded and forwarded to the agent specialized in the plots, soon you recieve a call from the agent, Thank you!"            
    elif "residental" in user_input:
        return "Perfect!Your query have been recorded and forwarded to the agent specialized in the residental properties, soon you recieve a call from the agent, Thank you!"
    elif "commercial" in user_input:
        return "Perfect!Your query have been recorded and forwarded to the agent specialized in the commercial properties, soon you recieve a call from the agent, Thank you!"            
    elif "price" in user_input:
        return "The average price depends on location. Please mention the city or area."
    elif "contact" in user_input:
        return "You can reach our agent at +91-9876543210."
    else:
        return "Sorry, I didn’t understand. Can you rephrase?"


# 🔸 Initialize DB and run app
if __name__ == '__main__':
    init_db()
    app.run(debug=True)



