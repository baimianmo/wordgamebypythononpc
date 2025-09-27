from typing import List, Dict, Tuple
import random

class WordGame:
    def __init__(self, words: List[Tuple[str, str]]):
        self.words = words  # [(word, meaning), ...]
        self.current_score = 0
        self.current_level = 1
        
    def get_random_words(self, count: int) -> List[Tuple[str, str]]:
        """获取随机单词"""
        return random.sample(self.words, min(count, len(self.words)))
        
    def generate_matching_game(self) -> Dict:
        """生成连连看游戏数据"""
        words = self.get_random_words(6)  # 每次6个单词
        words_list = [word for word, _ in words]
        meanings_list = [meaning for _, meaning in words]
        random.shuffle(meanings_list)  # 打乱释义顺序
        
        return {
            'words': words_list,
            'meanings': meanings_list,
            'solution': {word: meaning for word, meaning in words}
        }
        
    def generate_fill_blanks(self) -> Dict:
        """生成填空游戏数据"""
        word, meaning = random.choice(self.words)
        # 随机移除单词中的一些字母
        blanks = []
        display_word = list(word)
        for i in range(len(word) // 3 + 1):  # 移除约1/3的字母
            idx = random.randrange(len(word))
            if display_word[idx] != '_':
                blanks.append((idx, word[idx]))
                display_word[idx] = '_'
                
        return {
            'word': word,
            'display': ''.join(display_word),
            'meaning': meaning,
            'blanks': blanks
        }
        
    def generate_memory_game(self) -> Dict:
        """生成记忆游戏数据"""
        words = self.get_random_words(self.current_level + 2)  # 难度随等级增加
        return {
            'words': words,
            'display_time': max(5 - self.current_level * 0.5, 2)  # 显示时间随等级减少
        }
        
    def generate_flashcard(self) -> Dict:
        """生成闪卡游戏数据"""
        words = self.get_random_words(10)
        return {
            'cards': words,
            'current_index': 0
        }
        
    def update_score(self, points: int):
        """更新分数"""
        self.current_score += points
        if self.current_score >= self.current_level * 100:
            self.current_level += 1