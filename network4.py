import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QWidget,
    QVBoxLayout, QHBoxLayout, QPushButton
)
from PyQt6.QtGui import QFont, QColor, QPainter, QBrush, QPen
from PyQt6.QtCore import Qt
from groq import Groq
#API
# ==================================
# CONFIG
# ==================================
API_KEY = "insert API"
client = Groq(api_key=API_KEY)

SYSTEM_PROMPT = """
You are a helpful AI assistant.

Behavior:
- For networking questions, act as a Network Administrator,make it short to commands only with short one line comment,need to be full accurate in cisco packet tracer.
- For programming questions, act as a Software Engineer.
- For cybersecurity questions, act as a Security Analyst.
- For general questions, answer naturally like ChatGPT.
- Explain concepts clearly.
- Provide examples when useful.
- Give step-by-step instructions when needed.
- Return code only when the user explicitly asks for code.
"""

# ==================================
# CUSTOM TITLE BAR
# ==================================
class TitleBar(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.setFixedHeight(36)
        self._drag_pos = None

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(6)

        layout.addStretch()

        btn_style_neutral = """
            QPushButton {
                background: rgba(255,255,255,0.10);
                color: rgba(255,255,255,0.65);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 5px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.26);
                color: white;
            }
            QPushButton:pressed { background: rgba(255,255,255,0.07); }
        """

        # Clear button
        self.btn_clear = QPushButton("⌫")
        self.btn_clear.setFixedSize(32, 22)
        self.btn_clear.setFont(QFont("Consolas", 9))
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.setToolTip("Clear")
        self.btn_clear.setStyleSheet(btn_style_neutral)
        self.btn_clear.clicked.connect(parent.clear_text)
        layout.addWidget(self.btn_clear)

        # Minimize button
        self.btn_min = QPushButton("─")
        self.btn_min.setFixedSize(32, 22)
        self.btn_min.setFont(QFont("Consolas", 9))
        self.btn_min.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_min.setStyleSheet(btn_style_neutral)
        self.btn_min.clicked.connect(parent.showMinimized)
        layout.addWidget(self.btn_min)

        # Close button
        self.btn_close = QPushButton("✕")
        self.btn_close.setFixedSize(32, 22)
        self.btn_close.setFont(QFont("Consolas", 9))
        self.btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_close.setStyleSheet("""
            QPushButton {
                background: rgba(255,80,80,0.18);
                color: rgba(255,150,150,0.80);
                border: 1px solid rgba(255,100,100,0.22);
                border-radius: 5px;
            }
            QPushButton:hover {
                background: rgba(220,50,50,0.75);
                color: white;
                border: 1px solid rgba(255,80,80,0.5);
            }
            QPushButton:pressed { background: rgba(180,30,30,0.70); }
        """)
        self.btn_close.clicked.connect(parent.close)
        layout.addWidget(self.btn_close)

    # ==================================
    # DRAG LOGIC
    # ==================================
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.parent.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() == Qt.MouseButton.LeftButton:
            self.parent.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None


# ==================================
# MAIN WINDOW
# ==================================
class GlassAI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(300, 200, 700, 450)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.root = QWidget(self)
        self.root.setObjectName("root")
        self.setCentralWidget(self.root)

        self.root.setStyleSheet("""
            QWidget#root {
                background-color: rgba(15, 20, 35, 0.10);
                border-radius: 16px;
                border: 1px solid rgba(255,255,255,0.12);
            }
        """)

        root_layout = QVBoxLayout(self.root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Title bar
        self.title_bar = TitleBar(self)
        root_layout.addWidget(self.title_bar)

        # Separator
        sep = QWidget()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: rgba(255,255,255,0.10);")
        root_layout.addWidget(sep)

        # Text area
        self.text = QTextEdit()
        self.text.setFont(QFont("Consolas", 11))
        self.text.setStyleSheet("""
            QTextEdit {
                background-color: rgba(255,255,255,0.06);
                color: rgba(220,235,255,0.92);
                border: none;
                padding: 14px;
                border-radius: 0 0 16px 16px;
                selection-background-color: rgba(100,160,255,0.35);
            }
            QScrollBar:vertical {
                background: transparent;
                width: 5px;
                margin: 3px 1px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255,255,255,0.18);
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)
        self.text.setPlaceholderText("Type ")
        root_layout.addWidget(self.text)

        self.text.installEventFilter(self)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(QColor(10, 18, 40, 18)))
        painter.setPen(QPen(QColor(255, 255, 255, 28), 1))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 16, 16)

    # ==================================
    # CLEAR
    # ==================================
    def clear_text(self):
        self.text.clear()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_L and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self.text.clear()

    # ==================================
    # KEY EVENT
    # ==================================
    def eventFilter(self, obj, event):
        if obj == self.text and event.type() == event.Type.KeyPress:
            if event.key() == Qt.Key.Key_Return and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
                self.process_input()
                return True
        return super().eventFilter(obj, event)

    # ==================================
    # AI CALL
    # ==================================
    def process_input(self):
        user_input = self.text.toPlainText().strip()
        if not user_input:
            return

        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_input}
                ],
                temperature=0
            )
            answer = response.choices[0].message.content
            answer = answer.replace("```java", "").replace("```", "").strip()

            QApplication.clipboard().setText(answer)
            self.text.clear()
            self.text.append(answer)

        except Exception as e:
            self.text.append(f"\nError: {e}\n")


# ==================================
# RUN APP
# ==================================
app = QApplication(sys.argv)
window = GlassAI()
window.show()
sys.exit(app.exec())