import sqlite3
from datetime import datetime

class JobDatabase:
    def __init__(self, db_name="jobs.db"):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                company TEXT,
                location TEXT,
                description TEXT,
                url TEXT UNIQUE,
                source TEXT,
                match_score INTEGER,
                scraped_date TEXT,
                applied INTEGER DEFAULT 0,
                applied_date TEXT
            )
        ''')
        self.conn.commit()
    
    def add_job(self, title, company, location, description, url, source, match_score):
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO jobs (title, company, location, description, url, source, match_score, scraped_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, company, location, description, url, source, match_score, datetime.now().isoformat()))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def mark_applied(self, job_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE jobs SET applied = 1, applied_date = ? WHERE id = ?
        ''', (datetime.now().isoformat(), job_id))
        self.conn.commit()
    
    def get_unapplied_jobs(self, min_score=70):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM jobs WHERE applied = 0 AND match_score >= ? ORDER BY match_score DESC
        ''', (min_score,))
        return cursor.fetchall()
    
    def get_stats(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM jobs WHERE applied = 1')
        applied = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM jobs WHERE applied = 0')
        pending = cursor.fetchone()[0]
        return {"applied": applied, "pending": pending}
    
    def close(self):
        self.conn.close()
