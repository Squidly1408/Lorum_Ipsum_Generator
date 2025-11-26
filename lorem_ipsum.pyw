import sys
import random
from textwrap import wrap

from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QFont, QGuiApplication, QIcon
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QButtonGroup,
    QSpinBox,
    QTextEdit,
    QPushButton,
    QSizePolicy
)


LOREM_WORDS = (
    "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor "
    "incididunt ut labore et dolore magna aliqua ut enim ad minim veniam quis "
    "nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat "
    "duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore "
    "eu fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt "
    "in culpa qui officia deserunt mollit anim id est laborum"
).split()


# -------------------------- LOREM GENERATOR --------------------------
class LoremIpsumGenerator:
    @staticmethod
    def generate_words(count: int) -> str:
        return " ".join(random.choice(LOREM_WORDS) for _ in range(count))

    @staticmethod
    def generate_sentences(count: int, min_words=6, max_words=16) -> str:
        sentences = []
        for _ in range(count):
            n_words = random.randint(min_words, max_words)
            words = " ".join(random.choice(LOREM_WORDS) for _ in range(n_words))
            sentences.append(words.capitalize() + ".")
        return " ".join(sentences)

    @staticmethod
    def generate_paragraphs(count: int) -> str:
        return "\n\n".join(LoremIpsumGenerator.generate_sentences(random.randint(3, 6)) for _ in range(count))

    @staticmethod
    def generate_characters(count: int) -> str:
        base = LoremIpsumGenerator.generate_paragraphs(4)
        while len(base) < count:
            base += " " + LoremIpsumGenerator.generate_paragraphs(1)
        return base[:count]

    @staticmethod
    def generate_lines(count: int, line_length=60) -> str:
        text = LoremIpsumGenerator.generate_words(count * 10)
        wrapped = wrap(text, line_length)
        return "\n".join(wrapped[:count])


# ==================== MAIN WINDOW WITH CUSTOM TITLE BAR ====================
class CustomTitleBar(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.start = QPoint()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 4)

        # Logo
        logo_label = QLabel()
        logo_label.setFixedSize(24, 24)
        svg = QSvgRenderer("./images/logo.svg")
        pix = QIcon("./images/logo.svg").pixmap(24, 24)
        logo_label.setPixmap(pix)

        # Title text
        title_lbl = QLabel("Quick Lorem Ipsum")
        title_lbl.setStyleSheet("font-size: 13pt; font-weight: bold; color: #e8e8e8; margin-left: 8px;")

        layout.addWidget(logo_label)
        layout.addWidget(title_lbl)
        layout.addStretch()

        

        self.setFixedHeight(34)
        self.setStyleSheet("""
            QWidget {
                background-color: #0f0f0f;
                border-bottom: 1px solid #222222;
            }
            QPushButton#titleButton {
                background: #181818;
                color: #cccccc;
                border-radius: 2px;
            }
            QPushButton#titleButton:hover {
                background: #202020;
            }
            QPushButton#titleButtonClose {
                background: #181818;
                color: #e06666;
                border-radius: 2px;
            }
            QPushButton#titleButtonClose:hover {
                background: #aa0000;
                color: white;
            }
        """)

    # --- Allow clicking + dragging the custom bar ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.start = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            delta = event.globalPosition().toPoint() - self.start
            self.parent.move(self.parent.x() + delta.x(), self.parent.y() + delta.y())
            self.start = event.globalPosition().toPoint()


class LoremWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # ---------- Frameless Window ----------
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # App Icon
        self.setWindowIcon(QIcon("./images/logo.svg"))

        # Background wrapper
        bg = QWidget()
        bg.setObjectName("background")
        bg_layout = QVBoxLayout(bg)
        bg_layout.setContentsMargins(1, 1, 1, 1)

        # Title bar
        self.title_bar = CustomTitleBar(self)
        bg_layout.addWidget(self.title_bar)

        # Main content container
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(18, 18, 18, 18)
        content_layout.setSpacing(14)

        # Add to wrapper
        bg_layout.addWidget(content)
        self.setCentralWidget(bg)

        # ---------------- UI CONTENT (unchanged logic) ----------------

        title = QLabel("Lorem Ipsum Generator")
        f = QFont()
        f.setPointSize(14)
        f.setBold(True)
        title.setFont(f)

        subtitle = QLabel("Generate placeholder text instantly.")
        subtitle.setStyleSheet("color: #b0b0b0;")

        content_layout.addWidget(title)
        content_layout.addWidget(subtitle)

        # Mode row
        mode_row = QHBoxLayout()
        mode_label = QLabel("Mode:")
        mode_label.setFixedWidth(60)
        mode_row.addWidget(mode_label)

        self.mode_group = QButtonGroup(self)
        self.mode_words = QRadioButton("Words")
        self.mode_sentences = QRadioButton("Sentences")
        self.mode_paragraphs = QRadioButton("Paragraphs")
        self.mode_chars = QRadioButton("Characters")
        self.mode_lines = QRadioButton("Lines")

        for i, r in enumerate([
            self.mode_words, self.mode_sentences,
            self.mode_paragraphs, self.mode_chars,
            self.mode_lines
        ]):
            self.mode_group.addButton(r, i)
            mode_row.addWidget(r)

        self.mode_sentences.setChecked(True)
        mode_row.addStretch()
        content_layout.addLayout(mode_row)

        # Amount row
        amount_row = QHBoxLayout()
        amount_row.addWidget(QLabel("Amount:"))
        self.amount_spin = QSpinBox()
        self.amount_spin.setRange(1, 9999)
        amount_row.addWidget(self.amount_spin)
        amount_row.addStretch()
        content_layout.addLayout(amount_row)

        # Preview
        content_layout.addWidget(QLabel("Preview:"))
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        content_layout.addWidget(self.preview)

        # Buttons
        btn_row = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancel")
        self.btn_generate = QPushButton("Regenerate")
        self.btn_copy = QPushButton("Copy & Close")
        btn_row.addWidget(self.btn_cancel)
        btn_row.addStretch()
        btn_row.addWidget(self.btn_generate)
        btn_row.addWidget(self.btn_copy)
        content_layout.addLayout(btn_row)

        self._apply_style()
        self._connect_signals()
        self._regenerate()

        # Size + Center
        self.resize(600, 460)
        screen = QGuiApplication.primaryScreen().geometry()
        self.move((screen.width() - self.width()) // 2,
                  (screen.height() - self.height()) // 2)

    # ---------------- STYLE ----------------
    def _apply_style(self):
        self.setStyleSheet("""
            #background {
                background-color: #101010;
                border-radius: 10px;
            }
            QLabel, QRadioButton {
                color: #f0f0f0;
            }
            QSpinBox, QTextEdit {
                background-color: #181818;
                color: #f0f0f0;
                border: 1px solid #303030;
                border-radius: 6px;
            }
            QPushButton {
                padding: 8px 16px;
                border-radius: 8px;
                background-color: #262626;
                color: white;
            }
            QPushButton:hover {
                background-color: #333333;
            }
            QPushButton:pressed {
                background-color: #444444;
            }
        """)

    # ---------------- SIGNALS ----------------
    def _connect_signals(self):
        self.btn_generate.clicked.connect(self._regenerate)
        self.btn_copy.clicked.connect(self._copy_and_close)
        self.btn_cancel.clicked.connect(self.close)

    # ---------------- LOGIC (unchanged) ----------------
    def _current_mode(self):
        if self.mode_words.isChecked(): return "words"
        if self.mode_sentences.isChecked(): return "sentences"
        if self.mode_paragraphs.isChecked(): return "paragraphs"
        if self.mode_chars.isChecked(): return "characters"
        if self.mode_lines.isChecked(): return "lines"

    def _regenerate(self):
        amount = self.amount_spin.value()
        mode = self._current_mode()

        if mode == "words":
            text = LoremIpsumGenerator.generate_words(amount)
        elif mode == "sentences":
            text = LoremIpsumGenerator.generate_sentences(amount)
        elif mode == "paragraphs":
            text = LoremIpsumGenerator.generate_paragraphs(amount)
        elif mode == "characters":
            text = LoremIpsumGenerator.generate_characters(amount)
        else:
            text = LoremIpsumGenerator.generate_lines(amount)

        self.preview.setPlainText(text)

    def _copy_and_close(self):
        QGuiApplication.clipboard().setText(self.preview.toPlainText())
        self.close()


def main():
    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps)
    window = LoremWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
