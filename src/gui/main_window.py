from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, 
                           QPushButton, QLabel, QSlider, QComboBox,
                           QLineEdit, QHBoxLayout, QTabWidget,
                           QTextEdit, QProgressBar, QMessageBox,
                           QListWidget, QListWidgetItem, QCalendarWidget,
                           QSpinBox, QStackedWidget)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor
from src.utils.audio_manager import AudioManager, AccentType
from src.core.memory_manager import MemoryManager
from src.core.word_database import WordDatabase
from src.core.statistics_manager import StatisticsManager
from src.core.study_plan_manager import StudyPlanManager
from src.utils.path_helper import get_resource_path
from src.gui.game_widgets import MatchingGame, FillBlanksGame, MemoryGame, FlashcardGame
from src.core.word_game import WordGame
import random
from datetime import date

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        db_path = get_resource_path("data/words.db")
        self.audio_manager = AudioManager()
        self.memory_manager = MemoryManager(db_path)
        self.word_database = WordDatabase(db_path)
        self.statistics_manager = StatisticsManager(db_path)
        self.study_plan_manager = StudyPlanManager(db_path)
        self.current_word = ""
        self.words_to_learn = []
        self.correct_count = 0
        self.total_count = 0
        self.word_game = None
        
        # 设置全局默认字体大小
        self.setStyleSheet("""
            QLabel, QPushButton, QComboBox, QSpinBox { font-size: 14px; }
            QTabWidget::tab-bar { font-size: 16px; }
            QTabBar::tab { font-size: 16px; padding: 8px 16px; }
            QMessageBox { font-size: 14px; }
            QListWidget { font-size: 14px; }
            QTextEdit { font-size: 14px; }
        """)
        
        self.init_ui()
        self.start_review_timer()
        self.load_words()
        
    def init_ui(self):
        self.setWindowTitle("英语单词学习")
        self.setGeometry(100, 100, 800, 600)
        
        # 创建标签页
        tab_widget = QTabWidget()
        self.setCentralWidget(tab_widget)
        
        # 学习页面
        study_tab = QWidget()
        study_layout = QVBoxLayout()
        
        # 年级和单元选择
        grade_layout = QHBoxLayout()
        grade_label = QLabel("年级:")
        grade_label.setStyleSheet("font-size: 14px;")
        self.grade_combo = QComboBox()
        self.grade_combo.setStyleSheet("font-size: 14px;")
        self.grade_combo.addItems(["一年级", "二年级", "三年级"])
        semester_label = QLabel("学期:")
        semester_label.setStyleSheet("font-size: 14px;")
        self.semester_combo = QComboBox()
        self.semester_combo.setStyleSheet("font-size: 14px;")
        self.semester_combo.addItems(["上册", "下册"])
        self.grade_combo.currentIndexChanged.connect(self.load_words)
        self.semester_combo.currentIndexChanged.connect(self.load_words)
        grade_layout.addWidget(grade_label)
        grade_layout.addWidget(self.grade_combo)
        grade_layout.addWidget(semester_label)
        grade_layout.addWidget(self.semester_combo)
        study_layout.addLayout(grade_layout)
        
        # 进度显示
        progress_layout = QHBoxLayout()
        self.progress_label = QLabel("学习进度：")
        self.progress_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_label)
        progress_layout.addWidget(self.progress_bar)
        study_layout.addLayout(progress_layout)
        
        # 单词显示区域
        self.word_label = QLabel("准备开始学习...")
        self.word_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.word_label.setStyleSheet("font-size: 42px; font-weight: bold; color: #2c3e50;")  # 增大到42px
        study_layout.addWidget(self.word_label)
        
        # 释义显示
        self.meaning_label = QLabel("")
        self.meaning_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.meaning_label.setStyleSheet("font-size: 28px; color: #34495e;")  # 增大到28px
        study_layout.addWidget(self.meaning_label)
        
        # 输入区域
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("输入单词...")
        self.input_edit.returnPressed.connect(self.check_word)
        self.input_edit.setMinimumHeight(45)  # 增加输入框高度
        self.input_edit.setStyleSheet("""
            QLineEdit {
                font-size: 28px;
                padding: 5px 10px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        study_layout.addWidget(self.input_edit)
        
        # 语音控制
        accent_layout = QHBoxLayout()
        accent_label = QLabel("口音:")
        accent_label.setStyleSheet("font-size: 14px;")
        self.accent_combo = QComboBox()
        self.accent_combo.setStyleSheet("font-size: 14px;")
        self.accent_combo.addItems(["美式英语", "英式英语"])
        self.accent_combo.currentIndexChanged.connect(self.change_accent)
        accent_layout.addWidget(accent_label)
        accent_layout.addWidget(self.accent_combo)
        study_layout.addLayout(accent_layout)
        
        # 语速控制
        speed_layout = QHBoxLayout()
        speed_label = QLabel("语速:")
        speed_label.setStyleSheet("font-size: 14px;")
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(50)
        self.speed_slider.setMaximum(300)
        self.speed_slider.setValue(150)
        self.speed_slider.valueChanged.connect(self.change_speed)
        speed_layout.addWidget(speed_label)
        speed_layout.addWidget(self.speed_slider)
        study_layout.addLayout(speed_layout)
        
        # 功能按钮
        button_layout = QHBoxLayout()
        self.speak_button = QPushButton("发音")
        self.check_button = QPushButton("检查")
        self.next_button = QPushButton("下一个")
        button_style = """
            QPushButton {
                font-size: 16px;
                padding: 8px 16px;
                min-width: 100px;
                border: none;
                border-radius: 4px;
                background-color: #3498db;
                color: white;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #2574a9;
            }
        """
        self.speak_button.setStyleSheet(button_style)
        self.check_button.setStyleSheet(button_style)
        self.next_button.setStyleSheet(button_style)
        self.speak_button.clicked.connect(self.pronounce_word)
        self.check_button.clicked.connect(self.check_word)
        self.next_button.clicked.connect(self.next_word)
        button_layout.addWidget(self.speak_button)
        button_layout.addWidget(self.check_button)
        button_layout.addWidget(self.next_button)
        study_layout.addLayout(button_layout)
        
        # 复习提醒
        self.review_label = QLabel("")
        self.review_label.setStyleSheet("font-size: 14px; color: #e74c3c; font-weight: bold;")
        study_layout.addWidget(self.review_label)
        
        study_tab.setLayout(study_layout)
        
        # 词库管理页面
        wordlist_tab = QWidget()
        wordlist_layout = QVBoxLayout()
        
        # 添加单词区域
        add_word_layout = QHBoxLayout()
        self.new_word_edit = QLineEdit()
        self.new_word_edit.setPlaceholderText("新单词")
        self.new_meaning_edit = QLineEdit()
        self.new_meaning_edit.setPlaceholderText("释义")
        add_button = QPushButton("添加")
        add_button.clicked.connect(self.add_new_word)
        add_word_layout.addWidget(self.new_word_edit)
        add_word_layout.addWidget(self.new_meaning_edit)
        add_word_layout.addWidget(add_button)
        wordlist_layout.addLayout(add_word_layout)
        
        # 词库显示区域
        self.wordlist_text = QTextEdit()
        self.wordlist_text.setReadOnly(True)
        wordlist_layout.addWidget(self.wordlist_text)
        
        wordlist_tab.setLayout(wordlist_layout)
        
        # 添加标签页
        tab_widget.addTab(study_tab, "学习")
        tab_widget.addTab(wordlist_tab, "词库")
        
        # 添加统计页面
        stats_tab = QWidget()
        stats_layout = QVBoxLayout()
        
        # 日历视图
        self.calendar = QCalendarWidget()
        self.calendar.clicked.connect(self.show_day_statistics)
        stats_layout.addWidget(self.calendar)
        
        # 统计信息显示
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout.addWidget(self.stats_text)
        
        # 成就列表
        achievement_label = QLabel("成就:")
        stats_layout.addWidget(achievement_label)
        
        self.achievement_list = QListWidget()
        stats_layout.addWidget(self.achievement_list)
        
        stats_tab.setLayout(stats_layout)
        
        # 添加错词本页面
        mistakes_tab = QWidget()
        mistakes_layout = QVBoxLayout()
        
        self.mistakes_list = QListWidget()
        mistakes_layout.addWidget(self.mistakes_list)
        
        review_button = QPushButton("复习错词")
        review_button.clicked.connect(self.review_mistakes)
        mistakes_layout.addWidget(review_button)
        
        mistakes_tab.setLayout(mistakes_layout)
        
        # 将新页面添加到标签页
        tab_widget.addTab(stats_tab, "统计")
        tab_widget.addTab(mistakes_tab, "错词本")
        
        # 添加学习计划标签页
        plan_tab = QWidget()
        plan_layout = QVBoxLayout()
        
        # 设置每日目标
        target_group = QWidget()
        target_layout = QHBoxLayout()
        
        daily_label = QLabel("每日新词目标:")
        self.daily_target_spin = QSpinBox()
        self.daily_target_spin.setRange(1, 100)
        self.daily_target_spin.setValue(10)
        
        review_label = QLabel("每日复习目标:")
        self.review_target_spin = QSpinBox()
        self.review_target_spin.setRange(1, 100)
        self.review_target_spin.setValue(20)
        
        target_layout.addWidget(daily_label)
        target_layout.addWidget(self.daily_target_spin)
        target_layout.addWidget(review_label)
        target_layout.addWidget(self.review_target_spin)
        target_group.setLayout(target_layout)
        plan_layout.addWidget(target_group)
        
        # 保存计划按钮
        save_plan_button = QPushButton("保存学习计划")
        save_plan_button.clicked.connect(self.save_study_plan)
        plan_layout.addWidget(save_plan_button)
        
        # 今日进度显示
        self.today_progress_label = QLabel()
        plan_layout.addWidget(self.today_progress_label)
        
        # 连续达标显示
        self.streak_label = QLabel()
        plan_layout.addWidget(self.streak_label)
        
        plan_tab.setLayout(plan_layout)
        tab_widget.addTab(plan_tab, "学习计划")
        
        # 添加游戏标签页
        game_tab = QWidget()
        game_layout = QVBoxLayout()
        
        # 添加年级和学期选择
        game_grade_layout = QHBoxLayout()
        game_grade_label = QLabel("年级:")
        self.game_grade_combo = QComboBox()
        self.game_grade_combo.addItems(["一年级", "二年级", "三年级"])
        game_semester_label = QLabel("学期:")
        self.game_semester_combo = QComboBox()
        self.game_semester_combo.addItems(["上册", "下册"])
        
        game_grade_layout.addWidget(game_grade_label)
        game_grade_layout.addWidget(self.game_grade_combo)
        game_grade_layout.addWidget(game_semester_label)
        game_grade_layout.addWidget(self.game_semester_combo)
        game_layout.addLayout(game_grade_layout)

        # 游戏选择按钮
        game_buttons_layout = QHBoxLayout()
        
        matching_btn = QPushButton("连连看")
        matching_btn.clicked.connect(lambda: self.start_game('matching'))
        game_buttons_layout.addWidget(matching_btn)
        
        fill_blanks_btn = QPushButton("填空")
        fill_blanks_btn.clicked.connect(lambda: self.start_game('fill_blanks'))
        game_buttons_layout.addWidget(fill_blanks_btn)
        
        memory_btn = QPushButton("记忆")
        memory_btn.clicked.connect(lambda: self.start_game('memory'))
        game_buttons_layout.addWidget(memory_btn)
        
        flashcard_btn = QPushButton("闪卡")
        flashcard_btn.clicked.connect(lambda: self.start_game('flashcard'))
        game_buttons_layout.addWidget(flashcard_btn)
        
        game_layout.addLayout(game_buttons_layout)
        
        # 分数显示
        self.score_label = QLabel("当前分数: 0")
        game_layout.addWidget(self.score_label)
        
        # 游戏容器
        self.game_container = QStackedWidget()
        game_layout.addWidget(self.game_container)
        
        game_tab.setLayout(game_layout)
        tab_widget.addTab(game_tab, "游戏")
        
        # 更新词库显示
        self.update_wordlist_display()
        
        # 更新统计显示
        self.update_statistics()
        self.update_achievements()
        
        # 加载当前计划
        self.load_current_plan()
        self.update_progress_display()
        
    def add_new_word(self):
        """添加新单词到词库"""
        word = self.new_word_edit.text().strip()
        meaning = self.new_meaning_edit.text().strip()
        if word and meaning:
            self.word_database.add_word(word, meaning)
            self.update_wordlist_display()
            self.new_word_edit.clear()
            self.new_meaning_edit.clear()
            
    def update_wordlist_display(self):
        """更新词库显示"""
        words = self.word_database.get_all_words()
        display_text = ""
        for word, meaning in words:
            display_text += f"{word}: {meaning}\n"
        self.wordlist_text.setText(display_text)
        
        # 更新进度条
        total_words = len(words)
        if total_words > 0:
            completed_words = len([w for w, _ in words if self.memory_manager.get_word_stage(w) == 9])
            progress = (completed_words / total_words) * 100
            self.progress_bar.setValue(int(progress))
            self.progress_label.setText(f"学习进度：{completed_words}/{total_words}")
        
    def start_review_timer(self):
        """每分钟检查一次是否有需要复习的单词"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_review_words)
        self.timer.start(60000)  # 60000毫秒 = 1分钟
        
    def check_review_words(self):
        """检查需要复习的单词"""
        words = self.memory_manager.get_words_to_review()
        if words:
            self.review_label.setText(f"您有 {len(words)} 个单词需要复习！")
        else:
            self.review_label.setText("")
            
    def change_accent(self, index):
        """改变口音设置"""
        accent = AccentType.US if index == 0 else AccentType.UK
        self.audio_manager.set_accent(accent)
        
    def change_speed(self, value):
        """改变语速"""
        self.audio_manager.set_speed(value)
        
    def pronounce_word(self):
        """播放当前单词"""
        if self.current_word:
            self.audio_manager.speak(self.current_word)
            
    def check_word(self):
        """检查用户输入是否正确，并记录统计信息"""
        user_input = self.input_edit.text().strip().lower()
        if self.current_word and user_input:
            is_correct = user_input == self.current_word.lower()
            self.memory_manager.update_review_result(self.current_word, is_correct)
            
            # 更新统计
            self.total_count += 1
            if is_correct:
                self.correct_count += 1
                
            self.input_edit.setStyleSheet(
                "background-color: #90EE90;" if is_correct else "background-color: #FFB6C1;"
            )
            
            # 每10个单词保存一次统计
            if self.total_count % 10 == 0:
                self.statistics_manager.record_study_session(
                    self.total_count,
                    self.correct_count,
                    len(self.memory_manager.get_words_to_review())
                )
                self.update_statistics()
                self.update_achievements()
                
            # 更新今日进度
            progress = self.study_plan_manager.get_daily_progress() or {'words_learned': 0, 'words_reviewed': 0}
            self.study_plan_manager.update_daily_progress(
                progress['words_learned'] + (1 if is_correct else 0),
                progress['words_reviewed']
            )
            self.update_progress_display()
                
    def next_word(self):
        """显示下一个单词"""
        if not self.words_to_learn:
            QMessageBox.information(self, "提示", "已完成所有单词！")
            return
            
        self.current_word, meaning = self.words_to_learn.pop(0)
        self.word_label.setText(self.current_word)
        self.meaning_label.setText(meaning)
        self.input_edit.clear()
        self.input_edit.setStyleSheet("")
        
    def load_words(self):
        """加载选定年级和学期的单词"""
        grade = self.grade_combo.currentText()
        semester = 1 if self.semester_combo.currentText() == "上册" else 2
        
        words = self.word_database.get_words_by_grade(grade, semester)
        if not words:
            QMessageBox.warning(self, "提示", "当前年级学期没有可用的单词")
            return
            
        self.words_to_learn = [(word, meaning) for word, meaning in words]
        random.shuffle(self.words_to_learn)
        
        # 更新进度
        total_words = len(self.words_to_learn)
        completed = sum(1 for word, _ in self.words_to_learn 
                       if self.memory_manager.get_word_stage(word) == 9)
        self.update_progress(completed, total_words)
        
        # 显示第一个单词
        self.next_word()
        
    def update_progress(self, completed: int, total: int):
        """更新进度显示"""
        if total > 0:
            progress = (completed / total) * 100
            self.progress_bar.setValue(int(progress))
            self.progress_label.setText(f"学习进度：{completed}/{total}")
            
    def show_day_statistics(self):
        """显示选中日期的学习统计"""
        selected_date = self.calendar.selectedDate().toPyDate().isoformat()
        stats = self.statistics_manager.get_daily_statistics(1)
        
        for stat in stats:
            if stat['date'] == selected_date:
                text = f"学习单词：{stat['word_count']}个\n"
                text += f"正确单词：{stat['correct_count']}个\n"
                text += f"复习单词：{stat['review_count']}个\n"
                text += f"正确率：{stat['accuracy']*100:.1f}%"
                self.stats_text.setText(text)
                return
                
        self.stats_text.setText("当日无学习记录")
        
    def update_statistics(self):
        """更新统计信息"""
        stats = self.statistics_manager.get_daily_statistics(7)  # 获取最近7天的统计
        text = "最近7天学习情况：\n\n"
        
        for stat in stats:
            text += f"{stat['date']}:\n"
            text += f"  学习：{stat['word_count']}个词\n"
            text += f"  正确率：{stat['accuracy']*100:.1f}%\n"
            
        self.stats_text.setText(text)
        
    def update_achievements(self):
        """更新成就列表"""
        self.achievement_list.clear()
        achievements = self.statistics_manager.get_achievements()
        
        for achievement in achievements:
            item = QListWidgetItem(
                f"{achievement['name']}: {achievement['description']}"
            )
            if achievement['unlocked']:
                item.setBackground(QColor('#90EE90'))  # 浅绿色背景
            self.achievement_list.addItem(item)
            
    def review_mistakes(self):
        """开始错词复习"""
        error_prone_words = self.memory_manager.get_error_prone_words()
        if not error_prone_words:
            QMessageBox.information(self, "提示", "暂无需要复习的错词！")
            return
            
        self.words_to_learn = [(word, self.word_database.get_word(word)['meaning']) 
                              for word in error_prone_words]
        self.next_word()
        
    def save_study_plan(self):
        """保存新的学习计划"""
        daily_target = self.daily_target_spin.value()
        review_target = self.review_target_spin.value()
        
        self.study_plan_manager.set_study_plan(daily_target, review_target)
        self.update_progress_display()
        QMessageBox.information(self, "成功", "学习计划已更新！")
        
    def load_current_plan(self):
        """加载当前学习计划"""
        plan = self.study_plan_manager.get_current_plan()
        if plan:
            self.daily_target_spin.setValue(plan['daily_target'])
            self.review_target_spin.setValue(plan['review_target'])
            
    def update_progress_display(self):
        """更新进度显示"""
        today_progress = self.study_plan_manager.get_daily_progress()
        if today_progress:
            text = f"今日进度：\n"
            text += f"已学习：{today_progress['words_learned']}个新词\n"
            text += f"已复习：{today_progress['words_reviewed']}个单词\n"
            text += "今日目标：" + ("已达成✓" if today_progress['target_achieved'] else "未达成")
            self.today_progress_label.setText(text)
        else:
            self.today_progress_label.setText("今日尚未开始学习")
            
        streak = self.study_plan_manager.get_streak_days()
        self.streak_label.setText(f"连续达标：{streak}天")
        
    def start_game(self, game_type: str):
        """开始新游戏"""
        # 根据游戏页面的选择加载单词
        grade = self.game_grade_combo.currentText()
        semester = 1 if self.game_semester_combo.currentText() == "上册" else 2
        
        words = self.word_database.get_words_by_grade(grade, semester)
        if not words:
            QMessageBox.warning(self, "提示", "当前年级学期没有可用的单词")
            return
            
        self.words_to_learn = [(word, meaning) for word, meaning in words]
        random.shuffle(self.words_to_learn)
        
        # 创建游戏管理器
        self.word_game = WordGame(self.words_to_learn)
            
        # 清理之前的游戏界面
        while self.game_container.count() > 0:
            widget = self.game_container.widget(0)
            self.game_container.removeWidget(widget)
            widget.deleteLater()
            
        # 创建新游戏
        game_widget = None
        if game_type == 'matching':
            game_data = self.word_game.generate_matching_game()
            game_widget = MatchingGame(game_data, self.on_game_complete, self.word_game)
        elif game_type == 'fill_blanks':
            game_data = self.word_game.generate_fill_blanks()
            game_widget = FillBlanksGame(game_data, self.on_game_complete)
        elif game_type == 'memory':
            game_data = self.word_game.generate_memory_game()
            game_widget = MemoryGame(game_data, self.on_game_complete)
        elif game_type == 'flashcard':
            game_data = self.word_game.generate_flashcard()
            game_widget = FlashcardGame(game_data, self.on_game_complete)
            
        if game_widget:
            self.game_container.addWidget(game_widget)
            self.game_container.setCurrentWidget(game_widget)
            
    def on_game_complete(self, points: int):
        """游戏完成时的回调"""
        if self.word_game:
            self.word_game.update_score(points)
            self.score_label.setText(f"当前分数: {self.word_game.current_score} (等级 {self.word_game.current_level})")
            # 更新学习记录
            self.statistics_manager.record_study_session(
                self.total_count + 1,
                self.correct_count + 1,
                len(self.memory_manager.get_words_to_review())
            )