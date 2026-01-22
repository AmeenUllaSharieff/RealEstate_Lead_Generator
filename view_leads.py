import sqlite3

conn = sqlite3.connect('leads.db')
c = conn.cursor()

c.execute("SELECT * FROM leads")
rows = c.fetchall()

print("\nStored Leads:")
print("----------------------------")
for row in rows:
    print(f"ID: {row[0]}, Name: {row[1]}, Phone: {row[2]}, Email: {row[3]}, City: {row[4]}, Interest: {row[5]}")

conn.close()
