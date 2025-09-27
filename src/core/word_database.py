import sqlite3
from typing import List, Dict, Tuple

class WordDatabase:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
        
    def create_tables(self):
        cursor = self.conn.cursor()
        # 创建年级表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
        ''')
        
        # 创建单词表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL,
            meaning TEXT NOT NULL,
            grade_id INTEGER,
            semester INTEGER,  -- 1: 上册, 2: 下册
            FOREIGN KEY (grade_id) REFERENCES grades(id),
            UNIQUE(word, grade_id, semester)
        )
        ''')
        
        self.conn.commit()
        
    def add_grade(self, grade_name: str) -> int:
        """添加年级"""
        cursor = self.conn.cursor()
        cursor.execute('INSERT OR IGNORE INTO grades (name) VALUES (?)', (grade_name,))
        self.conn.commit()
        
        cursor.execute('SELECT id FROM grades WHERE name = ?', (grade_name,))
        return cursor.fetchone()[0]
        
    def add_words(self, grade_name: str, semester: int, word_list: List[Tuple[str, str]]):
        """添加单词列表
        Args:
            grade_name: 年级名称
            semester: 学期 (1: 上册, 2: 下册)
            word_list: 单词列表，每个元素为 (word, meaning) 元组
        """
        grade_id = self.add_grade(grade_name)
        
        cursor = self.conn.cursor()
        for word, meaning in word_list:
            cursor.execute('''
            INSERT OR REPLACE INTO words (word, meaning, grade_id, semester)
            VALUES (?, ?, ?, ?)
            ''', (word.strip(), meaning.strip(), grade_id, semester))
            
        self.conn.commit()
        
    def get_word(self, word: str) -> Dict:
        """获取单词信息"""
        cursor = self.conn.cursor()
        cursor.execute('''
        SELECT word, meaning FROM words WHERE word = ?
        ''', (word,))
        row = cursor.fetchone()
        if row:
            return {'word': row[0], 'meaning': row[1]}
        return {}
        
    def get_all_words(self) -> List[Tuple[str, str]]:
        """获取所有单词"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT word, meaning FROM words')
        return cursor.fetchall()
        
    def get_words_by_grade(self, grade_name: str, semester: int) -> List[Tuple[str, str]]:
        """获取指定年级学期的单词列表"""
        cursor = self.conn.cursor()
        cursor.execute('''
        SELECT word, meaning FROM words
        JOIN grades ON words.grade_id = grades.id
        WHERE grades.name = ? AND words.semester = ?
        ''', (grade_name, semester))
        return cursor.fetchall()