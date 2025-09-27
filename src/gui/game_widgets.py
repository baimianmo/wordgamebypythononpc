from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                           QPushButton, QLabel, QGridLayout,
                           QLineEdit, QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from src.utils.audio_manager import AudioManager  # 添加 AudioManager 导入

class MatchingGame(QWidget):
    def __init__(self, game_data: dict, on_complete=None, word_game=None):
        super().__init__()
        self.game_data = game_data
        self.on_complete = on_complete
        self.word_game = word_game  # 保存WordGame实例以便生成新的游戏数据
        self.selected_word = None
        self.selected_meaning = None
        self.matched_pairs = set()
        self.audio_manager = AudioManager()  # 添加音频管理器
        self.flash_count = 0  # 用于记录闪烁次数
        self.flash_timer = QTimer()  # 添加闪烁计时器
        self.flash_timer.timeout.connect(self.flash_wrong_match)
        
        # 预定义样式
        self.default_style = """
            QPushButton {
                font-size: 24px;
                padding: 10px;
                min-height: 40px;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #f8f9fa;
            }
        """
        
        self.selected_style = """
            QPushButton {
                font-size: 24px;
                padding: 10px;
                min-height: 40px;
                background-color: #e8f0fe;
                border: 2px solid #4285f4;
                border-radius: 5px;
            }
        """
        
        self.matched_style = """
            QPushButton {
                font-size: 24px;
                padding: 10px;
                min-height: 40px;
                background-color: #90EE90;
                border: 2px solid #2ecc71;
                border-radius: 5px;
            }
        """
        
        self.init_ui()
        
    def init_ui(self):
        layout = QHBoxLayout()
        
        # 左侧单词列表
        words_layout = QVBoxLayout()
        self.word_buttons = []
        for word in self.game_data['words']:
            btn = QPushButton(word)
            btn.setStyleSheet(self.default_style)
            btn.clicked.connect(lambda x, w=word: self.word_clicked(w))
            self.word_buttons.append(btn)
            words_layout.addWidget(btn)
            
        # 右侧释义列表
        meanings_layout = QVBoxLayout()
        self.meaning_buttons = []
        for meaning in self.game_data['meanings']:
            btn = QPushButton(meaning)
            btn.setStyleSheet(self.default_style)
            btn.clicked.connect(lambda x, m=meaning: self.meaning_clicked(m))
            self.meaning_buttons.append(btn)
            meanings_layout.addWidget(btn)
            
        layout.addLayout(words_layout)
        layout.addLayout(meanings_layout)
        self.setLayout(layout)
        
    def word_clicked(self, word):
        if word in self.matched_pairs:
            return
            
        self.selected_word = word
        # 立即更新选中状态
        self.update_button_styles()
        # 播放单词发音
        self.audio_manager.speak(word)
        self.check_match()
        
    def meaning_clicked(self, meaning):
        if meaning in self.matched_pairs:
            return
            
        self.selected_meaning = meaning
        # 立即更新选中状态
        self.update_button_styles()
        self.check_match()
        
    def update_button_styles(self):
        """统一更新所有按钮样式"""
        # 更新单词按钮样式
        for btn in self.word_buttons:
            if btn.text() in self.matched_pairs:
                btn.setStyleSheet(self.matched_style)
            elif btn.text() == self.selected_word:
                btn.setStyleSheet(self.selected_style)
            else:
                btn.setStyleSheet(self.default_style)
                
        # 更新释义按钮样式
        for btn in self.meaning_buttons:
            if btn.text() in self.matched_pairs:
                btn.setStyleSheet(self.matched_style)
            elif btn.text() == self.selected_meaning:
                btn.setStyleSheet(self.selected_style)
            else:
                btn.setStyleSheet(self.default_style)
                
    def check_match(self):
        """检查匹配"""
        if self.selected_word and self.selected_meaning:
            if self.game_data['solution'][self.selected_word] == self.selected_meaning:
                self.matched_pairs.add(self.selected_word)
                self.matched_pairs.add(self.selected_meaning)
                # 立即更新匹配成功的样式
                self.update_button_styles()
                
                if len(self.matched_pairs) == len(self.game_data['words']) * 2:
                    if self.on_complete:
                        self.on_complete(10)
                    # 只保留加载下一组单词的延迟，确保用户能看到匹配成功的效果
                    QTimer.singleShot(300, self.load_next_words)
            else:
                # 错误匹配时启动闪烁效果
                self.flash_count = 0
                self.flash_timer.start(200)
                
            self.selected_word = None
            self.selected_meaning = None
            
    def flash_wrong_match(self):
        """处理错误匹配的闪烁效果"""
        self.flash_count += 1
        
        # 获取之前选中的按钮
        word_button = None
        meaning_button = None
        for btn in self.word_buttons:
            if btn.styleSheet() == self.selected_style:
                word_button = btn
        for btn in self.meaning_buttons:
            if btn.styleSheet() == self.selected_style:
                meaning_button = btn
        
        # 闪烁效果
        if self.flash_count % 2 == 1:  # 显示红色
            style = """
                QPushButton {
                    font-size: 24px;
                    padding: 10px;
                    min-height: 40px;
                    background-color: #ffe6e6;
                    border: 2px solid #ff0000;
                    border-radius: 5px;
                }
            """
        else:  # 恢复默认
            style = self.default_style
            
        if word_button:
            word_button.setStyleSheet(style)
        if meaning_button:
            meaning_button.setStyleSheet(style)
            
        # 减少闪烁次数和间隔，提高响应速度
        if self.flash_count >= 4:  # 减少为2次完整闪烁
            self.flash_timer.stop()
            self.flash_count = 0
            self.update_button_styles()  # 直接更新所有按钮样式
            
    def load_next_words(self):
        """加载下一组单词"""
        if self.word_game:
            new_game_data = self.word_game.generate_matching_game()
            self.game_data = new_game_data
            self.matched_pairs.clear()
            self.selected_word = None
            self.selected_meaning = None
            
            # 先获取现有布局
            old_layout = self.layout()
            if old_layout:
                # 清理旧布局中的所有部件
                while old_layout.count():
                    item = old_layout.takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()
                # 删除旧布局
                QWidget().setLayout(old_layout)
            
            # 创建新布局
            words_layout = QVBoxLayout()
            self.word_buttons = []
            for word in self.game_data['words']:
                btn = QPushButton(word)
                btn.setStyleSheet(self.default_style)
                btn.clicked.connect(lambda x, w=word: self.word_clicked(w))
                self.word_buttons.append(btn)
                words_layout.addWidget(btn)
                
            # 右侧释义列表
            meanings_layout = QVBoxLayout()
            self.meaning_buttons = []
            for meaning in self.game_data['meanings']:
                btn = QPushButton(meaning)
                btn.setStyleSheet(self.default_style)
                btn.clicked.connect(lambda x, m=meaning: self.meaning_clicked(m))
                self.meaning_buttons.append(btn)
                meanings_layout.addWidget(btn)
                
            # 创建主布局并添加子布局
            main_layout = QHBoxLayout()
            main_layout.addLayout(words_layout)
            main_layout.addLayout(meanings_layout)
            
            # 设置新布局
            self.setLayout(main_layout)
            
    def update_buttons(self):
        """更新已匹配按钮的样式"""
        for btn in self.word_buttons + self.meaning_buttons:
            if btn.text() in self.matched_pairs:
                btn.setEnabled(False)
                btn.setStyleSheet(self.matched_style)

class FillBlanksGame(QWidget):
    def __init__(self, game_data: dict, on_complete=None):
        super().__init__()
        self.game_data = game_data
        self.on_complete = on_complete
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 显示释义
        meaning_label = QLabel(f"释义: {self.game_data['meaning']}")
        meaning_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        meaning_label.setStyleSheet("font-size: 24px; color: #34495e;")
        layout.addWidget(meaning_label)
        
        # 显示带空格的单词
        word_label = QLabel(self.game_data['display'])
        word_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        word_label.setStyleSheet("font-size: 36px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(word_label)
        
        # 输入框
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("输入完整单词...")
        self.input_edit.returnPressed.connect(self.check_answer)
        self.input_edit.setMinimumHeight(40)
        self.input_edit.setStyleSheet("""
            QLineEdit {
                font-size: 24px;
                padding: 5px 10px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        layout.addWidget(self.input_edit)
        
        # 检查按钮
        check_button = QPushButton("检查")
        check_button.setStyleSheet("font-size: 20px; padding: 8px;")
        check_button.clicked.connect(self.check_answer)
        layout.addWidget(check_button)
        
        self.setLayout(layout)
        
    def check_answer(self):
        answer = self.input_edit.text().strip().lower()
        if answer == self.game_data['word'].lower():
            if self.on_complete:
                self.on_complete(5)  # 答对奖励5分
            QMessageBox.information(self, "正确", "回答正确！")
        else:
            QMessageBox.warning(self, "错误", "请再试一次！")

class MemoryGame(QWidget):
    def __init__(self, game_data: dict, on_complete=None):
        super().__init__()
        self.game_data = game_data
        self.on_complete = on_complete
        self.current_word_index = 0
        self.showing_word = True
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 显示单词/释义
        self.display_label = QLabel()
        self.display_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.display_label.setStyleSheet("""
            QLabel {
                font-size: 36px;
                font-weight: bold;
                color: #2c3e50;
                padding: 20px;
            }
        """)
        layout.addWidget(self.display_label)
        
        # 输入框和按钮在记忆阶段隐藏
        self.input_container = QWidget()
        input_layout = QVBoxLayout()
        
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("输入单词...")
        self.input_edit.returnPressed.connect(self.check_answer)
        self.input_edit.setMinimumHeight(40)
        self.input_edit.setStyleSheet("""
            QLineEdit {
                font-size: 24px;
                padding: 5px 10px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        input_layout.addWidget(self.input_edit)
        
        check_button = QPushButton("检查")
        check_button.setStyleSheet("""
            QPushButton {
                font-size: 20px;
                padding: 8px;
                min-height: 40px;
            }
        """)
        check_button.clicked.connect(self.check_answer)
        input_layout.addWidget(check_button)
        
        self.input_container.setLayout(input_layout)
        self.input_container.hide()
        layout.addWidget(self.input_container)
        
        self.setLayout(layout)
        self.start_display()
        
    def start_display(self):
        """开始显示单词序列"""
        self.show_next_word()
        
    def show_next_word(self):
        """显示下一个单词"""
        if self.current_word_index < len(self.game_data['words']):
            word, meaning = self.game_data['words'][self.current_word_index]
            if self.showing_word:
                self.display_label.setText(word)
                QTimer.singleShot(int(self.game_data['display_time'] * 1000), 
                                self.show_meaning)
            else:
                self.display_label.setText(meaning)
                QTimer.singleShot(1000, self.next_word)
                
    def show_meaning(self):
        """显示当前单词的释义"""
        self.showing_word = False
        self.show_next_word()
        
    def next_word(self):
        """进入下一个单词"""
        self.current_word_index += 1
        self.showing_word = True
        if self.current_word_index < len(self.game_data['words']):
            self.show_next_word()
        else:
            self.start_test()
            
    def start_test(self):
        """开始测试阶段"""
        self.current_word_index = 0
        self.correct_count = 0
        self.display_label.setText(
            self.game_data['words'][0][1]  # 显示第一个单词的释义
        )
        self.input_container.show()
        
    def check_answer(self):
        """检查答案"""
        answer = self.input_edit.text().strip().lower()
        correct_word = self.game_data['words'][self.current_word_index][0].lower()
        
        if answer == correct_word:
            self.correct_count += 1
            self.input_edit.setStyleSheet("background-color: #90EE90;")
        else:
            self.input_edit.setStyleSheet("background-color: #FFB6C1;")
            
        self.current_word_index += 1
        if self.current_word_index < len(self.game_data['words']):
            QTimer.singleShot(500, self.show_next_question)
        else:
            if self.on_complete:
                score = int((self.correct_count / len(self.game_data['words'])) * 20)
                self.on_complete(score)
            QMessageBox.information(self, "完成", 
                                  f"游戏结束！\n正确率: {self.correct_count}/{len(self.game_data['words'])}")
                                  
    def show_next_question(self):
        """显示下一个问题"""
        self.input_edit.clear()
        self.input_edit.setStyleSheet("")
        self.display_label.setText(
            self.game_data['words'][self.current_word_index][1]
        )

class FlashcardGame(QWidget):
    def __init__(self, game_data: dict, on_complete=None):
        super().__init__()
        self.game_data = game_data
        self.on_complete = on_complete
        self.showing_word = True
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 显示卡片
        self.card_label = QLabel()
        self.card_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.card_label.setStyleSheet("""
            QLabel {
                font-size: 36px;
                font-weight: bold;
                color: #2c3e50;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 10px;
                padding: 30px;
                margin: 10px;
            }
            QLabel:hover {
                background-color: #f8f9fa;
            }
        """)
        self.card_label.mousePressEvent = self.flip_card
        layout.addWidget(self.card_label)
        
        # 导航按钮
        nav_layout = QHBoxLayout()
        prev_button = QPushButton("上一个")
        next_button = QPushButton("下一个")
        for btn in [prev_button, next_button]:
            btn.setStyleSheet("""
                QPushButton {
                    font-size: 20px;
                    padding: 8px 15px;
                    min-height: 40px;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #e8e8e8;
                }
            """)
        prev_button.clicked.connect(self.prev_card)
        next_button.clicked.connect(self.next_card)
        nav_layout.addWidget(prev_button)
        nav_layout.addWidget(next_button)
        layout.addLayout(nav_layout)
        
        self.setLayout(layout)
        self.update_card()
        
    def flip_card(self, event):
        """翻转卡片"""
        self.showing_word = not self.showing_word
        self.update_card()
        
    def update_card(self):
        """更新卡片显示"""
        current = self.game_data['current_index']
        word, meaning = self.game_data['cards'][current]
        self.card_label.setText(word if self.showing_word else meaning)
        
    def prev_card(self):
        """显示上一张卡片"""
        if self.game_data['current_index'] > 0:
            self.game_data['current_index'] -= 1
            self.showing_word = True
            self.update_card()
            
    def next_card(self):
        """显示下一张卡片"""
        if self.game_data['current_index'] < len(self.game_data['cards']) - 1:
            self.game_data['current_index'] += 1
            self.showing_word = True
            self.update_card()