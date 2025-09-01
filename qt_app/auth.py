import json, hashlib
from pathlib import Path
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QSizePolicy, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
USERS_FILE = DATA_DIR / "users.json"

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def ensure_default_users_file():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text(json.dumps({"admin": hash_password("admin")}, indent=2), encoding="utf-8")

def load_users() -> dict:
    ensure_default_users_file()
    try:
        return json.loads(USERS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_users(users: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")

class SignupDialog(QDialog):
    def __init__(self, users: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Account")
        self.setMinimumWidth(420)
        self.users = users

        layout = QVBoxLayout(self)
        title = QLabel("Create a new user")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Helvetica", 16, QFont.DemiBold))
        layout.addWidget(title)

        self.username = QLineEdit(placeholderText="Username")
        self.password = QLineEdit(placeholderText="Password (min 6 chars)")
        self.confirm = QLineEdit(placeholderText="Confirm Password")
        self.password.setEchoMode(QLineEdit.Password)
        self.confirm.setEchoMode(QLineEdit.Password)
        for w in (self.username, self.password, self.confirm):
            layout.addWidget(w)

        btn = QPushButton("Create Account")
        btn.clicked.connect(self._on_create)
        layout.addWidget(btn)

    def _on_create(self):
        user, pwd, cfm = self.username.text().strip(), self.password.text(), self.confirm.text()
        if not user or not pwd or not cfm:
            QMessageBox.warning(self, "Signup", "All fields are required."); return
        if len(pwd) < 6:
            QMessageBox.warning(self, "Signup", "Password too short."); return
        if pwd != cfm:
            QMessageBox.warning(self, "Signup", "Passwords do not match."); return
        if user in self.users:
            QMessageBox.warning(self, "Signup", "Username exists."); return
        self.users[user] = hash_password(pwd)
        save_users(self.users)
        QMessageBox.information(self, "Signup", "Account created.")
        self.accept()
