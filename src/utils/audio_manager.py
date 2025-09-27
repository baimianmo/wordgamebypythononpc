import pyttsx3
from enum import Enum
from typing import Optional

class AccentType(Enum):
    US = "com.apple.speech.synthesis.voice.Alex"  # 美式发音
    UK = "com.apple.speech.synthesis.voice.Daniel"  # 英式发音

class AudioManager:
    def __init__(self):
        self.engine = pyttsx3.init()
        self._setup_engine()
    
    def _setup_engine(self):
        """初始化语音引擎设置"""
        self.voices = self.engine.getProperty('voices')
        self.engine.setProperty('rate', 150)    # 速度
        self.engine.setProperty('volume', 1.0)  # 音量
    
    def set_speed(self, speed: int):
        """设置语速 (50-300)"""
        self.engine.setProperty('rate', speed)
    
    def set_accent(self, accent: AccentType):
        """设置口音类型"""
        for voice in self.voices:
            if voice.id == accent.value:
                self.engine.setProperty('voice', voice.id)
                break
    
    def speak(self, text: str):
        """播放文本"""
        self.engine.say(text)
        self.engine.runAndWait()