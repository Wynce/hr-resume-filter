import sqlite3
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any


class ResumeDatabase:
    def __init__(self, db_path: str = "resumes.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Initialize the database with the resumes table"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS resumes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT UNIQUE NOT NULL,
                    raw_text TEXT,
                    name TEXT,
                    email TEXT,
                    phone TEXT,
                    skills TEXT,
                    experience TEXT,
                    education TEXT,
                    processed_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'pending',
                    error_message TEXT
                )
            """
            )
            conn.commit()

    def insert_resume(
        self,
        filename: str,
        raw_text: str = None,
        name: str = None,
        email: str = None,
        phone: str = None,
        skills: str = None,
        experience: str = None,
        education: str = None,
        status: str = "success",
        error_message: str = None,
    ) -> int:
        """Insert or update a resume record"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Check if filename already exists
            cursor.execute("SELECT id FROM resumes WHERE filename = ?", (filename,))
            existing = cursor.fetchone()

            if existing:
                # Update existing record
                cursor.execute(
                    """
                    UPDATE resumes SET
                        raw_text = ?, name = ?, email = ?, phone = ?,
                        skills = ?, experience = ?, education = ?,
                        processed_date = CURRENT_TIMESTAMP, status = ?, error_message = ?
                    WHERE filename = ?
                """,
                    (
                        raw_text,
                        name,
                        email,
                        phone,
                        skills,
                        experience,
                        education,
                        status,
                        error_message,
                        filename,
                    ),
                )
                return existing[0]
            else:
                # Insert new record
                cursor.execute(
                    """
                    INSERT INTO resumes (filename, raw_text, name, email, phone,
                                       skills, experience, education, status, error_message)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        filename,
                        raw_text,
                        name,
                        email,
                        phone,
                        skills,
                        experience,
                        education,
                        status,
                        error_message,
                    ),
                )
                return cursor.lastrowid

    def get_resume(self, resume_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific resume by ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_resumes(self) -> List[Dict[str, Any]]:
        """Get all resumes"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM resumes ORDER BY processed_date DESC")
            return [dict(row) for row in cursor.fetchall()]

    def search_resumes(self, keyword: str, field: str = None) -> List[Dict[str, Any]]:
        """Search resumes by keyword in specified field or all text fields"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            if field and field in [
                "name",
                "email",
                "phone",
                "skills",
                "experience",
                "education",
                "raw_text",
            ]:
                query = f"SELECT * FROM resumes WHERE {field} LIKE ? ORDER BY processed_date DESC"
                cursor.execute(query, (f"%{keyword}%",))
            else:
                # Search in all text fields
                query = """
                    SELECT * FROM resumes WHERE
                        raw_text LIKE ? OR name LIKE ? OR email LIKE ? OR
                        phone LIKE ? OR skills LIKE ? OR experience LIKE ? OR education LIKE ?
                    ORDER BY processed_date DESC
                """
                pattern = f"%{keyword}%"
                cursor.execute(
                    query,
                    (pattern, pattern, pattern, pattern, pattern, pattern, pattern),
                )

            return [dict(row) for row in cursor.fetchall()]

    def get_resumes_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get resumes by status (success, error, pending)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM resumes WHERE status = ? ORDER BY processed_date DESC",
                (status,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_stats(self) -> Dict[str, int]:
        """Get processing statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT status, COUNT(*) FROM resumes GROUP BY status")
            stats = dict(cursor.fetchall())
            cursor.execute("SELECT COUNT(*) FROM resumes")
            stats["total"] = cursor.fetchone()[0]
            return stats

    def delete_resume(self, resume_id: int) -> bool:
        """Delete a resume by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
            return cursor.rowcount > 0
