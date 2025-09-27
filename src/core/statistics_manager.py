import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

class StatisticsManager:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
        
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_statistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            word_count INTEGER,
            correct_count INTEGER,
            review_count INTEGER
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            condition_type TEXT,
            condition_value INTEGER,
            unlocked INTEGER DEFAULT 0
        )
        ''')
        
        # 初始化成就
        self.init_achievements()
        self.conn.commit()
        
    def init_achievements(self):
        """初始化成就列表"""
        achievements = [
            ("初学者", "完成首次学习", "words_learned", 1),
            ("勤奋学习", "连续学习3天", "consecutive_days", 3),
            ("词汇达人", "掌握100个单词", "words_mastered", 100),
            ("完美记忆", "连续正确回答10个单词", "consecutive_correct", 10)
        ]
        
        cursor = self.conn.cursor()
        for name, desc, cond_type, cond_value in achievements:
            cursor.execute('''
            INSERT OR IGNORE INTO achievements 
            (name, description, condition_type, condition_value)
            VALUES (?, ?, ?, ?)
            ''', (name, desc, cond_type, cond_value))
            
    def record_study_session(self, word_count: int, correct_count: int, review_count: int):
        """记录学习情况"""
        today = datetime.now().date().isoformat()
        cursor = self.conn.cursor()
        
        cursor.execute('''
        INSERT OR REPLACE INTO study_statistics 
        (date, word_count, correct_count, review_count)
        VALUES (?, ?, ?, ?)
        ''', (today, word_count, correct_count, review_count))
        
        self.conn.commit()
        self.check_achievements()
        
    def get_daily_statistics(self, days: int = 7) -> List[Dict]:
        """获取最近n天的学习统计"""
        cursor = self.conn.cursor()
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days-1)
        
        cursor.execute('''
        SELECT date, word_count, correct_count, review_count 
        FROM study_statistics
        WHERE date >= ? AND date <= ?
        ORDER BY date
        ''', (start_date.isoformat(), end_date.isoformat()))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'date': row[0],
                'word_count': row[1],
                'correct_count': row[2],
                'review_count': row[3],
                'accuracy': row[2]/row[1] if row[1] > 0 else 0
            })
        return results
        
    def get_achievements(self) -> List[Dict]:
        """获取所有成就及其解锁状态"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM achievements')
        
        achievements = []
        for row in cursor.fetchall():
            achievements.append({
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'condition_type': row[3],
                'condition_value': row[4],
                'unlocked': bool(row[5])
            })
        return achievements
        
    def check_achievements(self):
        """检查并更新成就"""
        cursor = self.conn.cursor()
        
        # 检查连续学习天数
        cursor.execute('''
        SELECT COUNT(DISTINCT date) 
        FROM study_statistics 
        WHERE date >= date('now', '-3 days')
        ''')
        consecutive_days = cursor.fetchone()[0]
        
        # 更新相关成就
        if consecutive_days >= 3:
            cursor.execute('''
            UPDATE achievements 
            SET unlocked = 1 
            WHERE condition_type = 'consecutive_days' 
            AND condition_value <= ?
            ''', (consecutive_days,))
            
        self.conn.commit()