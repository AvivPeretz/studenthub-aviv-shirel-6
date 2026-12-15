# cart_panel_widget.py - component: the "My cart" panel (STU-601)
# Implements ICartView (without inheriting, see interfaces.py).
# Dumb view: it only draws what the presenter gives it. No decisions here.
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget

from interfaces import CartRow


class CartPanelWidget(QFrame):
    removeClicked = pyqtSignal(str)     # STU-602: course id of the row
    clearClicked = pyqtSignal()         # STU-602: the Clear cart button

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(240)
        self.setStyleSheet("CartPanelWidget { background: white; border: 1px solid #d0d5dd; border-radius: 8px; }")

        title = QLabel("My cart")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.message_label = QLabel("")
        self.message_label.setStyleSheet("color: #5a6378;")
        self.message_label.setWordWrap(True)

        self.rows_layout = QVBoxLayout()
        rows_container = QWidget()
        rows_container.setLayout(self.rows_layout)

        self.total_label = QLabel("")
        self.total_label.setStyleSheet("font-weight: bold;")
        self.clear_button = QPushButton("Clear cart")
        self.clear_button.setEnabled(False)
        self.clear_button.clicked.connect(self.clearClicked.emit)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(self.message_label)
        layout.addWidget(rows_container)
        layout.addStretch()
        layout.addWidget(self.total_label)
        layout.addWidget(self.clear_button)

    # --- ICartView ---
    def show_cart(self, rows: list[CartRow], total: str):
        self._clear_rows()
        self.message_label.setText("")
        for row in rows:
            self.rows_layout.addWidget(self._make_row(row))
        self.total_label.setText(f"Total: {total}")

    def show_empty(self, message: str):
        self._clear_rows()
        self.message_label.setText(message)
        self.total_label.setText("")

    def set_clear_enabled(self, enabled: bool):
        self.clear_button.setEnabled(enabled)

    def confirm(self, question: str) -> bool:
        """STU-602: the window asks. The presenter decides when and what to do."""
        answer = QMessageBox.question(self, "Clear cart", question)
        return answer == QMessageBox.StandardButton.Yes

    # --- drawing helpers ---
    def _make_row(self, row: CartRow) -> QWidget:
        widget = QWidget()
        line = QHBoxLayout(widget)
        line.setContentsMargins(0, 2, 0, 2)
        name = QLabel(row.name)
        name.setWordWrap(True)
        line.addWidget(name, 1)
        line.addWidget(QLabel(row.price))
        remove = QPushButton("✕")
        remove.setFixedWidth(28)
        remove.setToolTip("Remove from cart")
        remove.clicked.connect(lambda: self.removeClicked.emit(row.course_id))
        line.addWidget(remove)
        return widget

    def _clear_rows(self):
        while self.rows_layout.count():
            widget = self.rows_layout.takeAt(0).widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()
