from datetime import datetime, timedelta
from enum import Enum
from typing import List

class ReviewStage(Enum):
    STAGE_1 = 1  # 5分钟
    STAGE_2 = 2  # 30分钟
    STAGE_3 = 3  # 12小时
    STAGE_4 = 4  # 1天
    STAGE_5 = 5  # 2天
    STAGE_6 = 6  # 4天
    STAGE_7 = 7  # 7天
    STAGE_8 = 8  # 15天
    COMPLETED = 9  # 完成学习

class StudyRecord:
    def __init__(self, word: str):
        self.word = word
        self.stage = ReviewStage.STAGE_1
        self.next_review_time = datetime.now()
        self.error_count = 0
        self.review_history: List[bool] = []
        
    def get_next_review_time(self) -> datetime:
        now = datetime.now()
        if self.stage == ReviewStage.STAGE_1:
            return now + timedelta(minutes=5)
        elif self.stage == ReviewStage.STAGE_2:
            return now + timedelta(minutes=30)
        elif self.stage == ReviewStage.STAGE_3:
            return now + timedelta(hours=12)
        elif self.stage == ReviewStage.STAGE_4:
            return now + timedelta(days=1)
        elif self.stage == ReviewStage.STAGE_5:
            return now + timedelta(days=2)
        elif self.stage == ReviewStage.STAGE_6:
            return now + timedelta(days=4)
        elif self.stage == ReviewStage.STAGE_7:
            return now + timedelta(days=7)
        elif self.stage == ReviewStage.STAGE_8:
            return now + timedelta(days=15)
        return now