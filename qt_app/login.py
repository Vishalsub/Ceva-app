from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QFrame, QCheckBox, QMessageBox
from PySide6.QtGui import QFont, QPixmap, QIcon
from PySide6.QtCore import QSettings, Qt
from auth import load_users, hash_password, SignupDialog
from theme import apply_theme
from dashboard import DashboardWindow
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("CEVA", "SO101")
        self._users = load_users()
        self.setWindowTitle("SO-101 Login")
        self.setMinimumSize(520, 580)
        apply_theme(self)
        self._build_ui()
        self._auto_login()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        logo = QLabel()
        pix = QPixmap(str(ASSETS_DIR / "CEVA_Logo_Blue_HR.jpg"))
        if not pix.isNull():
            logo.setPixmap(pix.scaledToWidth(200))
        layout.addWidget(logo, alignment=Qt.AlignCenter)

        self.username = QLineEdit(placeholderText="Username")
        self.password = QLineEdit(placeholderText="Password")
        self.password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.username)
        layout.addWidget(self.password)

        self.remember = QCheckBox("Remember me")
        layout.addWidget(self.remember)

        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self._on_login)
        layout.addWidget(self.login_btn)

        self.sign_btn = QPushButton("Sign up")
        self.sign_btn.clicked.connect(self._on_signup)
        layout.addWidget(self.sign_btn)

    def _auto_login(self):
        auto_user = self.settings.value("auto_login_user", "")
        if auto_user and auto_user in self._users:
            self._open_dashboard(auto_user)

    def _on_signup(self):
        dlg = SignupDialog(self._users, self)
        if dlg.exec():
            self._users = load_users()

    def _on_login(self):
        user = self.username.text().strip()
        pwd = self.password.text()
        if self._users.get(user) == hash_password(pwd):
            if self.remember.isChecked():
                self.settings.setValue("auto_login_user", user)
            else:
                self.settings.remove("auto_login_user")
            self._open_dashboard(user)
        else:
            QMessageBox.critical(self, "Login Failed", "Invalid credentials.")

    def _open_dashboard(self, user):
        self.hide()
        self._dash = DashboardWindow(user, self.settings)
        apply_theme(self._dash)
        self._dash.show()
