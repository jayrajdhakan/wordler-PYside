import sys
import random
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QGridLayout,
    QPushButton, QLabel, QHBoxLayout, QDialog
)
from PySide6.QtCore import Qt, QPropertyAnimation, QPoint
from PySide6.QtGui import QFont


# ---------------- POPUP ---------------- #
class GamePopup(QDialog):
    def __init__(self, title, message, color):
        super().__init__()

        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setFixedSize(320, 220)

        self.setStyleSheet(f"""
        QDialog {{
            background:#121213;
            border:2px solid {color};
            border-radius:12px;
        }}
        QLabel {{
            color:white;
            font-size:16px;
        }}
        QPushButton {{
            background:{color};
            color:white;
            padding:10px;
            border-radius:6px;
            font-weight:bold;
        }}
        """)

        layout = QVBoxLayout()

        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size:18px; font-weight:bold;")

        msg_label = QLabel(message)
        msg_label.setAlignment(Qt.AlignCenter)

        btn = QPushButton("🔄 Play Again")
        btn.clicked.connect(self.accept)

        layout.addStretch()
        layout.addWidget(title_label)
        layout.addWidget(msg_label)
        layout.addStretch()
        layout.addWidget(btn)

        self.setLayout(layout)


# ---------------- TILE ---------------- #
class Tile(QLabel):
    def __init__(self):
        super().__init__()
        self.setFixedSize(60, 60)
        self.setAlignment(Qt.AlignCenter)
        self.setFont(QFont("Arial", 18, QFont.Bold))
        self.reset()

    def reset(self):
        self.setText("")
        self.setStyleSheet(
            "background:#121213; border:2px solid #555; color:white;"
        )

    def flip(self, color, letter):
        self.anim = QPropertyAnimation(self, b"geometry")
        self.anim.setDuration(150)

        geo = self.geometry()
        self.anim.setStartValue(geo)
        self.anim.setEndValue(
            geo.adjusted(0, geo.height()//2, 0, -geo.height()//2)
        )

        self.anim.finished.connect(lambda: self.set_mid(color, letter))
        self.anim.start()

    def set_mid(self, color, letter):
        self.setText(letter)
        self.setStyleSheet(
            f"background:{color}; color:white; border:2px solid #555;"
        )

        self.anim2 = QPropertyAnimation(self, b"geometry")
        geo = self.geometry()
        self.anim2.setDuration(150)
        self.anim2.setStartValue(geo)
        self.anim2.setEndValue(
            geo.adjusted(0, -geo.height()//2, 0, geo.height()//2)
        )
        self.anim2.start()


# ---------------- MAIN APP ---------------- #
class WordleApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Wordle Advanced")
        self.setFixedSize(420, 750)
        self.setFocusPolicy(Qt.StrongFocus)

        with open("words.txt") as f:
            self.words = [w.strip().lower() for w in f]

        self.answer = random.choice(self.words)
        self.current_row = 0
        self.current_guess = ""

        self.init_ui()
        self.setFocus()

    def showEvent(self, event):
        super().showEvent(event)
        self.setFocus()

    # ---------------- UI ---------------- #
    def init_ui(self):
        main = QVBoxLayout()
        main.setSpacing(15)

        # GRID
        self.grid = QGridLayout()
        self.grid.setSpacing(10)

        self.tiles = []
        for r in range(6):
            row = []
            for c in range(5):
                tile = Tile()
                self.grid.addWidget(tile, r, c)
                row.append(tile)
            self.tiles.append(row)

        main.addLayout(self.grid)

        # KEYBOARD
        self.keys = {}
        kb_layout = QVBoxLayout()
        kb_layout.setSpacing(10)

        rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]

        for row in rows:
            h = QHBoxLayout()
            h.setSpacing(5)
            h.addStretch()

            for ch in row:
                btn = QPushButton(ch)
                btn.setFixedSize(35, 50)

                btn.clicked.connect(lambda _, x=ch: self.handle_button_click(x.lower()))

                btn.setStyleSheet("""
                QPushButton {
                    background:#818384;
                    color:white;
                    border-radius:6px;
                    font-weight:bold;
                }
                """)

                h.addWidget(btn)
                self.keys[ch] = btn

            h.addStretch()
            kb_layout.addLayout(h)

        main.addLayout(kb_layout)

        # BUTTONS (EQUAL SIZE)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.hint_btn = QPushButton("💡 Hint")
        self.restart_btn = QPushButton("🔄 Restart")

        for btn in [self.hint_btn, self.restart_btn]:
            btn.setFixedHeight(45)
            btn.setMinimumWidth(150)

            btn.setStyleSheet("""
            QPushButton {
                background:#3a3a3c;
                color:white;
                border-radius:8px;
                font-weight:bold;
            }
            QPushButton:hover {
                background:#565758;
            }
            """)

        btn_layout.addStretch()
        btn_layout.addWidget(self.hint_btn)
        btn_layout.addWidget(self.restart_btn)
        btn_layout.addStretch()

        main.addLayout(btn_layout)

        self.hint_btn.clicked.connect(self.give_hint)
        self.restart_btn.clicked.connect(self.restart_game)

        self.setLayout(main)

    # ---------------- SHAKE ---------------- #
    def shake_row(self):
        for tile in self.tiles[self.current_row]:
            anim = QPropertyAnimation(tile, b"pos")
            anim.setDuration(250)

            original = tile.pos()
            anim.setKeyValueAt(0, original)
            anim.setKeyValueAt(0.25, original + QPoint(-6, 0))
            anim.setKeyValueAt(0.5, original + QPoint(6, 0))
            anim.setKeyValueAt(0.75, original + QPoint(-6, 0))
            anim.setKeyValueAt(1, original)

            anim.start()
            tile.anim = anim

    # ---------------- INPUT ---------------- #
    def keyPressEvent(self, event):
        event.accept()
        key = event.text().lower()

        if key.isalpha():
            self.handle_key(key)

        elif event.key() == Qt.Key_Backspace:
            self.current_guess = self.current_guess[:-1]
            self.update_tiles()

        elif event.key() in (Qt.Key_Return, Qt.Key_Enter):
            if len(self.current_guess) == 5:
                self.submit_guess()

    def handle_button_click(self, key):
        self.handle_key(key)
        self.setFocus()

    def handle_key(self, key):
        if len(self.current_guess) < 5:
            self.current_guess += key
            self.update_tiles()

    def update_tiles(self):
        for i in range(5):
            tile = self.tiles[self.current_row][i]
            tile.setText(
                self.current_guess[i].upper() if i < len(self.current_guess) else ""
            )

    # ---------------- GAME ---------------- #
    def submit_guess(self):
        guess = self.current_guess

        if guess not in self.words:
            self.shake_row()
            return

        result = ["⬛"] * 5
        temp = list(self.answer)

        for i in range(5):
            if guess[i] == self.answer[i]:
                result[i] = "🟩"
                temp[i] = None

        for i in range(5):
            if result[i] == "⬛" and guess[i] in temp:
                result[i] = "🟨"
                temp[temp.index(guess[i])] = None

        for i in range(5):
            tile = self.tiles[self.current_row][i]

            color = (
                "#538d4e" if result[i] == "🟩"
                else "#b59f3b" if result[i] == "🟨"
                else "#3a3a3c"
            )

            tile.flip(color, guess[i].upper())

            # ✅ KEYBOARD COLOR FIX
            key_btn = self.keys[guess[i].upper()]
            current_style = key_btn.styleSheet()

            if "#538d4e" in current_style:
                continue

            if color == "#538d4e":
                key_btn.setStyleSheet("background:#538d4e; color:white;")
            elif color == "#b59f3b":
                if "#b59f3b" not in current_style:
                    key_btn.setStyleSheet("background:#b59f3b; color:white;")
            else:
                key_btn.setStyleSheet("background:#3a3a3c; color:white;")

        self.current_row += 1
        self.current_guess = ""

        if guess == self.answer:
            GamePopup("🎉 You Win!", "Great job!", "#538d4e").exec()
            self.restart_game()

        elif self.current_row == 6:
            GamePopup(
                "💀 Game Over",
                f"The word was:\n{self.answer.upper()}",
                "#b59f3b"
            ).exec()
            self.restart_game()

    # ---------------- HINT ---------------- #
    def give_hint(self):
        letter = self.answer[random.choice([1, 2, 3])].upper()

        GamePopup(
            "💡 Hint",
            f"Letter: {letter}\n(Not correct position)",
            "#3a3a3c"
        ).exec()

        self.hint_btn.setDisabled(True)
        self.setFocus()

    # ---------------- RESTART ---------------- #
    def restart_game(self):
        self.answer = random.choice(self.words)
        self.current_row = 0
        self.current_guess = ""

        for row in self.tiles:
            for tile in row:
                tile.reset()

        for key in self.keys.values():
            key.setStyleSheet("background:#818384; color:white;")

        self.hint_btn.setDisabled(False)
        self.setFocus()


# ---------------- RUN ---------------- #
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WordleApp()
    window.show()
    sys.exit(app.exec())