import sqlite3
from datetime import datetime
from typing import List
from src.models.study_record import StudyRecord, ReviewStage

class MemoryManager:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS word_records (
            word TEXT PRIMARY KEY,
            stage INTEGER,
            next_review_time TEXT,
            error_count INTEGER,
            review_history TEXT
        )
        ''')
        self.conn.commit()
    
    def add_word(self, word: str):
        record = StudyRecord(word)
        cursor = self.conn.cursor()
        cursor.execute('''
        INSERT OR REPLACE INTO word_records 
        (word, stage, next_review_time, error_count, review_history)
        VALUES (?, ?, ?, ?, ?)
        ''', (word, record.stage.value, 
              record.next_review_time.isoformat(),
              record.error_count, ""))
        self.conn.commit()

    def update_review_result(self, word: str, is_correct: bool):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM word_records WHERE word = ?', (word,))
        row = cursor.fetchone()
        
        if row:
            record = StudyRecord(row[0])
            record.stage = ReviewStage(row[1])
            record.error_count = row[3]
            
            if is_correct:
                if record.stage != ReviewStage.COMPLETED:
                    record.stage = ReviewStage(record.stage.value + 1)
            else:
                record.error_count += 1
                record.stage = ReviewStage.STAGE_1
            
            record.next_review_time = record.get_next_review_time()
            
            cursor.execute('''
            UPDATE word_records 
            SET stage = ?, next_review_time = ?, error_count = ?
            WHERE word = ?
            ''', (record.stage.value, 
                  record.next_review_time.isoformat(),
                  record.error_count, word))
            self.conn.commit()

    def get_words_to_review(self) -> List[str]:
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute('''
        SELECT word FROM word_records 
        WHERE next_review_time <= ? 
        AND stage < ?
        ''', (now, ReviewStage.COMPLETED.value))
        return [row[0] for row in cursor.fetchall()]

    def get_error_prone_words(self, limit: int = 10) -> List[str]:
        cursor = self.conn.cursor()
        cursor.execute('''
        SELECT word FROM word_records 
        ORDER BY error_count DESC 
        LIMIT ?
        ''', (limit,))
        return [row[0] for row in cursor.fetchall()]

    def get_word_stage(self, word: str) -> int:
        """获取单词的学习阶段"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT stage FROM word_records WHERE word = ?', (word,))
        row = cursor.fetchone()
        return row[0] if row else 1