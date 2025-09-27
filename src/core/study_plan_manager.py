import sqlite3
from datetime import datetime, date
from typing import Dict, Optional

class StudyPlanManager:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
        
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            daily_target INTEGER NOT NULL,
            review_target INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT,
            is_active BOOLEAN DEFAULT 1
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_progress (
            date TEXT PRIMARY KEY,
            words_learned INTEGER DEFAULT 0,
            words_reviewed INTEGER DEFAULT 0,
            target_achieved BOOLEAN DEFAULT 0
        )
        ''')
        self.conn.commit()
        
    def set_study_plan(self, daily_target: int, review_target: int, 
                      start_date: date = None) -> None:
        """设置新的学习计划"""
        if start_date is None:
            start_date = date.today()
            
        cursor = self.conn.cursor()
        # 将之前的计划标记为非活动
        cursor.execute('''
        UPDATE study_plans SET is_active = 0, end_date = ?
        WHERE is_active = 1
        ''', (start_date.isoformat(),))
        
        # 创建新计划
        cursor.execute('''
        INSERT INTO study_plans 
        (daily_target, review_target, start_date, is_active)
        VALUES (?, ?, ?, 1)
        ''', (daily_target, review_target, start_date.isoformat()))
        
        self.conn.commit()
        
    def get_current_plan(self) -> Optional[Dict]:
        """获取当前活动的学习计划"""
        cursor = self.conn.cursor()
        cursor.execute('''
        SELECT daily_target, review_target, start_date, end_date
        FROM study_plans
        WHERE is_active = 1
        ''')
        row = cursor.fetchone()
        if row:
            return {
                'daily_target': row[0],
                'review_target': row[1],
                'start_date': row[2],
                'end_date': row[3]
            }
        return None
        
    def update_daily_progress(self, words_learned: int, words_reviewed: int) -> None:
        """更新每日进度"""
        today = date.today().isoformat()
        plan = self.get_current_plan()
        if not plan:
            return
            
        target_achieved = (words_learned >= plan['daily_target'] and 
                         words_reviewed >= plan['review_target'])
        
        cursor = self.conn.cursor()
        cursor.execute('''
        INSERT OR REPLACE INTO daily_progress
        (date, words_learned, words_reviewed, target_achieved)
        VALUES (?, ?, ?, ?)
        ''', (today, words_learned, words_reviewed, target_achieved))
        
        self.conn.commit()
        
    def get_daily_progress(self, target_date: date = None) -> Optional[Dict]:
        """获取指定日期的学习进度"""
        if target_date is None:
            target_date = date.today()
            
        cursor = self.conn.cursor()
        cursor.execute('''
        SELECT words_learned, words_reviewed, target_achieved
        FROM daily_progress
        WHERE date = ?
        ''', (target_date.isoformat(),))
        
        row = cursor.fetchone()
        if row:
            return {
                'words_learned': row[0],
                'words_reviewed': row[1],
                'target_achieved': bool(row[2])
            }
        return None
        
    def get_streak_days(self) -> int:
        """获取连续达标天数"""
        cursor = self.conn.cursor()
        cursor.execute('''
        SELECT COUNT(*) FROM (
            SELECT date FROM daily_progress
            WHERE target_achieved = 1
            AND date <= date('now')
            AND date > date('now', '-30 days')
            ORDER BY date DESC
        ) as t
        ''')
        return cursor.fetchone()[0]