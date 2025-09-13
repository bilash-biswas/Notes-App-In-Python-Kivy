import sqlite3
import os
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

@dataclass
class Note:
    id: int
    title: str
    content: str
    created_at: str
    updated_at: str

class NotesModel:
    def __init__(self, db_path='notes.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            conn.commit()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def get_all_notes(self) -> List[Note]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM notes ORDER BY updated_at DESC')
            rows = cursor.fetchall()
            return [Note(id=row[0], title=row[1], content=row[2], 
                        created_at=row[3], updated_at=row[4]) for row in rows]
    
    def get_note(self, note_id: int) -> Optional[Note]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM notes WHERE id = ?', (note_id,))
            row = cursor.fetchone()
            if row:
                return Note(id=row[0], title=row[1], content=row[2], 
                           created_at=row[3], updated_at=row[4])
            return None
    
    def create_note(self, title: str, content: str) -> Note:
        timestamp = datetime.now().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO notes (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)',
                (title, content, timestamp, timestamp)
            )
            conn.commit()
            note_id = cursor.lastrowid
            return Note(id=note_id, title=title, content=content, 
                       created_at=timestamp, updated_at=timestamp)
    
    def update_note(self, note_id: int, title: str, content: str) -> Optional[Note]:
        timestamp = datetime.now().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE notes SET title = ?, content = ?, updated_at = ? WHERE id = ?',
                (title, content, timestamp, note_id)
            )
            conn.commit()
            if cursor.rowcount > 0:
                return self.get_note(note_id)
            return None
    
    def delete_note(self, note_id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM notes WHERE id = ?', (note_id,))
            conn.commit()
            return cursor.rowcount > 0