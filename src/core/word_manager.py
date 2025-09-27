import json
import os
from typing import List, Dict

class WordManager:
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.words: Dict[str, Dict] = self._load_words()
        
    def _load_words(self) -> Dict[str, Dict]:
        """加载单词数据"""
        if not os.path.exists(self.data_path):
            return {}
            
        try:
            with open(self.data_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
            
    def save_words(self):
        """保存单词数据"""
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        with open(self.data_path, 'w', encoding='utf-8') as f:
            json.dump(self.words, f, ensure_ascii=False, indent=2)
            
    def add_word(self, word: str, meaning: str, example: str = ""):
        """添加新单词"""
        self.words[word] = {
            "meaning": meaning,
            "example": example
        }
        self.save_words()
        
    def get_word(self, word: str) -> Dict:
        """获取单词信息"""
        return self.words.get(word, {})
        
    def get_all_words(self) -> List[str]:
        """获取所有单词列表"""
        return list(self.words.keys())
        
    def remove_word(self, word: str):
        """删除单词"""
        if word in self.words:
            del self.words[word]
            self.save_words()