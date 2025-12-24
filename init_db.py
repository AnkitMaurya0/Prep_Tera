import sqlite3

def init_db():
    conn = sqlite3.connect("preptera.db")
    cursor = conn.cursor()

    # Run schema.sql
    with open("schema.sql", "r", encoding="utf-8") as f:
        cursor.executescript(f.read())

    # Insert default membership plans
    cursor.execute("INSERT INTO memberships (name, price, features) VALUES (?, ?, ?)", 
                   ("Basic", 29, '{"questions":50,"pdf_exports":20,"word_exports":0,"support":"basic"}'))
    cursor.execute("INSERT INTO memberships (name, price, features) VALUES (?, ?, ?)", 
                   ("Advanced", 49, '{"questions":200,"pdf_exports":"unlimited","word_exports":1,"support":"email"}'))
    cursor.execute("INSERT INTO memberships (name, price, features) VALUES (?, ?, ?)", 
                   ("Premium", 99, '{"questions":"unlimited","pdf_exports":"unlimited","word_exports":"all","support":"priority"}'))

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully with tables & membership plans!")

if __name__ == "__main__":
    init_db()
