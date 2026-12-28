import sqlite3

DB_NAME = "pet_health.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            species TEXT NOT NULL,
            breed TEXT,
            age REAL,
            weight REAL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER,
            visit_date TEXT,
            record_type TEXT,
            medicine_or_vaccine TEXT,
            notes TEXT,
            next_due_date TEXT,
            FOREIGN KEY (pet_id) REFERENCES pets(id)
        )
    ''')
    conn.commit()
    conn.close()

def add_pet(name, species, breed, age, weight):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO pets (name, species, breed, age, weight) VALUES (?, ?, ?, ?, ?)",
              (name, species, breed, age, weight))
    conn.commit()
    conn.close()

def get_pets():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM pets")
    rows = c.fetchall()
    conn.close()
    return rows

def add_record(pet_id, visit_date, record_type, medicine, notes, next_due):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO records (pet_id, visit_date, record_type, medicine_or_vaccine, notes, next_due_date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (pet_id, visit_date, record_type, medicine, notes, next_due))
    conn.commit()
    conn.close()

def get_records(pet_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT visit_date, record_type, medicine_or_vaccine, notes, next_due_date FROM records WHERE pet_id = ? ORDER BY id DESC", (pet_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def delete_pet(pet_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Delete the pet's health records first, then the pet profile
    c.execute("DELETE FROM records WHERE pet_id = ?", (pet_id,))
    c.execute("DELETE FROM pets WHERE id = ?", (pet_id,))
    conn.commit()
    conn.close()