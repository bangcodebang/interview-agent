# database.py

import sqlite3
import json
import threading
from contextlib import contextmanager
from datetime import datetime
from typing import List, Dict, Any, Optional
from config import DATABASE_PATH

class DatabaseManager:
    """
    Manages SQLite database operations with thread safety.
    """
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self._lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        """Initialize database with required tables and seed sample questions if empty."""
        with self._get_connection() as conn:
            c = conn.cursor()
            # --- Sessions Table ---
            c.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    candidate_name TEXT,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    status TEXT,
                    total_score REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # --- Questions Table ---
            c.execute("""
                CREATE TABLE IF NOT EXISTS questions (
                    question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    difficulty TEXT,
                    category TEXT,
                    expected_solution TEXT,
                    test_cases TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # --- Interview Turns Table ---
            c.execute("""
                CREATE TABLE IF NOT EXISTS interview_turns (
                    turn_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    question_id INTEGER,
                    turn_number INTEGER,
                    turn_type TEXT,  -- 'question', 'attempt', 'hint', etc.
                    content TEXT,
                    ai_response TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metrics TEXT,
                    persona TEXT,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id),
                    FOREIGN KEY (question_id) REFERENCES questions (question_id)
                )
            """)
            # --- Evaluations Table ---
            c.execute("""
                CREATE TABLE IF NOT EXISTS evaluations (
                    evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    question_id INTEGER,
                    code_submission TEXT,
                    correctness_score REAL,
                    efficiency_score REAL,
                    style_score REAL,
                    readability_score REAL,
                    overall_score REAL,
                    feedback TEXT,
                    evaluation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id),
                    FOREIGN KEY (question_id) REFERENCES questions (question_id)
                )
            """)
            conn.commit()
        self._populate_sample_questions()

    @contextmanager
    def _get_connection(self):
        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30.0)
            conn.row_factory = sqlite3.Row
            try:
                yield conn
            finally:
                conn.close()

    def _populate_sample_questions(self):
        """Add a few sample questions if empty."""
        sample_questions = [
            {
                'title': 'Two Sum',
                'description': ('Given an array of integers nums and an integer target, '
                                'return indices of the two numbers such that they add up to target.\n'
                                'Example: nums = [2,7,11,15], target = 9. Output: [0,1]'),
                'difficulty': 'Easy',
                'category': 'Array',
                'expected_solution': (
                    'def two_sum(nums, target):\n'
                    '    num_dict = {}\n'
                    '    for i, num in enumerate(nums):\n'
                    '        complement = target - num\n'
                    '        if complement in num_dict:\n'
                    '            return [num_dict[complement], i]\n'
                    '        num_dict[num] = i\n'
                    '    return []'
                ),
                'test_cases': json.dumps([
                    {'input': {'nums': [2, 7, 11, 15], 'target': 9}, 'expected': [0, 1]},
                    {'input': {'nums': [3, 2, 4], 'target': 6}, 'expected': [1, 2]},
                    {'input': {'nums': [3, 3], 'target': 6}, 'expected': [0, 1]}
                ])
            },
            {
                'title': 'Valid Parentheses',
                'description': ('Given a string s containing just the characters \'(\', \')\', \'{\', \'}\', '
                                '\'[\' and \']\', determine if the input string is valid.\n'
                                'Example: s = "()[]{}". Output: True'),
                'difficulty': 'Easy',
                'category': 'Stack',
                'expected_solution': (
                    'def is_valid(s):\n'
                    '    stack = []\n'
                    '    mapping = {")": "(", "}": "{", "]": "["}\n'
                    '    for char in s:\n'
                    '        if char in mapping:\n'
                    '            if not stack or stack.pop() != mapping[char]:\n'
                    '                return False\n'
                    '        else:\n'
                    '            stack.append(char)\n'
                    '    return not stack'
                ),
                'test_cases': json.dumps([
                    {'input': {'s': "()"}, 'expected': True},
                    {'input': {'s': "()[]{}"}, 'expected': True},
                    {'input': {'s': "(]"}, 'expected': False},
                    {'input': {'s': "([)]"}, 'expected': False}
                ])
            }
        ]
        with self._get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM questions")
            if c.fetchone()[0] == 0:
                for q in sample_questions:
                    c.execute("""
                        INSERT INTO questions
                        (title, description, difficulty, category, expected_solution, test_cases)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        q['title'],
                        q['description'],
                        q['difficulty'],
                        q['category'],
                        q['expected_solution'],
                        q['test_cases']
                    ))
                conn.commit()

    def create_session(self, session_id: str, candidate_name: str) -> bool:
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                c.execute("""
                    INSERT INTO sessions (session_id, candidate_name, start_time, status)
                    VALUES (?, ?, ?, 'active')
                """, (session_id, candidate_name, datetime.now()))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error creating session: {e}")
            return False

    def fetch_random_question(self, difficulty: str = None) -> Optional[Dict[str, Any]]:
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                if difficulty:
                    c.execute("""
                        SELECT * FROM questions WHERE difficulty = ? ORDER BY RANDOM() LIMIT 1
                    """, (difficulty,))
                else:
                    c.execute("SELECT * FROM questions ORDER BY RANDOM() LIMIT 1")
                row = c.fetchone()
                if row:
                    d = dict(row)
                    d["test_cases"] = json.loads(d["test_cases"]) if d.get("test_cases") else []
                    return d
                return None
        except Exception as e:
            print(f"Error fetching question: {e}")
            return None

    def log_turn(self, session_id: str, question_id: int, turn_number: int, 
                 turn_type: str, content: str, ai_response: str = None, 
                 metrics: Dict[str, Any] = None, persona: str = None) -> bool:
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                c.execute("""
                    INSERT INTO interview_turns 
                    (session_id, question_id, turn_number, turn_type, content, ai_response, metrics, persona)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    session_id, question_id, turn_number, turn_type, content,
                    ai_response, json.dumps(metrics) if metrics else None, persona
                ))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error logging turn: {e}")
            return False

    def save_evaluation(self, session_id: str, question_id: int, code_submission: str,
            correctness: float, efficiency: float, style: float,
            readability: float, overall: float, feedback: str) -> bool:
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                c.execute("""
                INSERT INTO evaluations (session_id, question_id, code_submission, correctness_score, 
                    efficiency_score, style_score, readability_score, overall_score, feedback)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", (
                    session_id, question_id, code_submission, correctness,
                    efficiency, style, readability, overall, feedback
                ))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error saving evaluation: {e}")
            return False

    def update_session_status(self, session_id: str, status: str, total_score: float = None) -> bool:
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                if total_score is not None:
                    c.execute("""
                    UPDATE sessions SET status = ?, total_score = ?, end_time = ? WHERE session_id = ?
                    """, (status, total_score, datetime.now(), session_id))
                else:
                    c.execute("UPDATE sessions SET status = ? WHERE session_id = ?", (status, session_id))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error updating session: {e}")
            return False

    def get_session_history(self, session_id: str) -> List[Dict[str, Any]]:
        try:
            with self._get_connection() as conn:
                c = conn.cursor()
                c.execute("""
                    SELECT t.*, q.title as question_title, q.difficulty
                    FROM interview_turns t
                    LEFT JOIN questions q ON t.question_id = q.question_id
                    WHERE t.session_id = ?
                    ORDER BY t.turn_number
                """, (session_id,))
                return [dict(row) for row in c.fetchall()]
        except Exception as e:
            print(f"Error fetching session history: {e}")
            return []

# Optionally, for direct seeding test:
if __name__ == "__main__":
    print("Initializing and seeding DB if empty...")
    db = DatabaseManager()
    q = db.fetch_random_question()
    print("Sample question:\n", q["title"] if q else "No question found.")
