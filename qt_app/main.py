from pathlib import Path
import json
import hashlib
import cv2
from PySide6.QtCore import Qt, QSettings, QTimer
from PySide6.QtGui import QFont, QIcon, QPixmap, QImage
from PySide6.QtWidgets import QStackedWidget
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QSizePolicy,
    QMessageBox,
    QCheckBox,
    QHBoxLayout,
    QDialog,
    QComboBox,
    QTextEdit,
    QGridLayout,
    QFileDialog,
)




PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = PROJECT_ROOT / "assets"
DATA_DIR = PROJECT_ROOT / "data"
USERS_FILE = DATA_DIR / "users.json"
QSS_DIR = Path(__file__).resolve().parent
QSS_DARK = QSS_DIR / "styles_dark.qss"
QSS_LIGHT = QSS_DIR / "styles_light.qss"


def apply_theme(widget: QWidget) -> None:
    # Default to dark theme
    qss_path = QSS_DARK
    if qss_path.exists():
        widget.setStyleSheet(qss_path.read_text(encoding="utf-8"))
def ensure_default_users_file() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text(json.dumps({"admin": hash_password("admin")}, indent=2), encoding="utf-8")


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def load_users() -> dict:
    ensure_default_users_file()
    try:
        return json.loads(USERS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_users(users: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")

def detect_cameras(max_test=5):
    """Return list of indices for available cameras."""
    available = []
    for i in range(max_test):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available.append(i)
            cap.release()
    return available


class SignupDialog(QDialog):
    def __init__(self, users: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Create Account")
        self.setMinimumWidth(420)
        self.users = users
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel("Create a new user")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Helvetica", 16, QFont.DemiBold))
        layout.addWidget(title)

        self.username = QLineEdit(self)
        self.username.setObjectName("Field")
        self.username.setPlaceholderText("Username")
        self.username.setClearButtonEnabled(True)
        self.username.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout.addWidget(self.username, alignment=Qt.AlignCenter)

        self.password = QLineEdit(self)
        self.password.setObjectName("Field")
        self.password.setPlaceholderText("Password (min 6 chars)")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setClearButtonEnabled(True)
        self.password.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout.addWidget(self.password, alignment=Qt.AlignCenter)

        self.confirm = QLineEdit(self)
        self.confirm.setObjectName("Field")
        self.confirm.setPlaceholderText("Confirm Password")
        self.confirm.setEchoMode(QLineEdit.Password)
        self.confirm.setClearButtonEnabled(True)
        self.confirm.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout.addWidget(self.confirm, alignment=Qt.AlignCenter)

        self.btn_create = QPushButton("Create Account", self)
        self.btn_create.setObjectName("PrimaryButton")
        self.btn_create.setMinimumHeight(44)
        self.btn_create.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.btn_create.clicked.connect(self._on_create)
        layout.addWidget(self.btn_create)

    def _on_create(self) -> None:
        user = self.username.text().strip()
        pwd = self.password.text()
        cfm = self.confirm.text()
        if not user or not pwd or not cfm:
            QMessageBox.warning(self, "Signup", "All fields are required.")
            return
        if " " in user:
            QMessageBox.warning(self, "Signup", "Username must not contain spaces.")
            return
        if len(pwd) < 6:
            QMessageBox.warning(self, "Signup", "Password must be at least 6 characters.")
            return
        if pwd != cfm:
            QMessageBox.warning(self, "Signup", "Passwords do not match.")
            return
        if user in self.users:
            QMessageBox.warning(self, "Signup", "Username already exists.")
            return
        self.users[user] = hash_password(pwd)
        save_users(self.users)
        QMessageBox.information(self, "Signup", "Account created. You can now log in.")
        self.accept()


# class DashboardWindow(QWidget):
#     def __init__(self, username: str, settings: QSettings) -> None:
#         super().__init__()
#         self.settings = settings
#         self.setWindowTitle("SO-101 Dashboard")
#         self.setObjectName("Root")
#         self.setMinimumSize(1100, 700)

#         root_layout = QHBoxLayout(self)

#         # === Sidebar ===
#         sidebar = QFrame()
#         sidebar.setObjectName("Sidebar")
#         sidebar.setFixedWidth(220)
#         side_layout = QVBoxLayout(sidebar)
#         side_layout.setContentsMargins(16, 24, 16, 24)
#         side_layout.setSpacing(20)

#         # Company Logo
#         logo_label = QLabel()
#         pix_logo = QPixmap(str(ASSETS_DIR / "CEVA_Logo_Blue_HR.jpg"))  # place your logo in assets/
#         if not pix_logo.isNull():
#             logo_label.setPixmap(pix_logo.scaledToWidth(160, Qt.SmoothTransformation))
#         logo_label.setAlignment(Qt.AlignCenter)
#         side_layout.addWidget(logo_label)

#         # Sidebar buttons
#         btn_home = QPushButton("Home")
#         btn_dashboard = QPushButton("Dashboard")
#         btn_ai = QPushButton("AI Training")
#         btn_eval = QPushButton("Evaluation")
#         btn_task = QPushButton("Select Task")
#         btn_exit = QPushButton("Exit")

#         for b in (btn_home, btn_dashboard, btn_ai, btn_eval, btn_task, btn_exit):
#             b.setMinimumHeight(40)
#             b.setObjectName("SidebarButton")
#             side_layout.addWidget(b)

#         side_layout.addStretch(1)
#         root_layout.addWidget(sidebar)

#         # === Main Area with Stacked Pages ===
#         self.stack = QStackedWidget()
#         root_layout.addWidget(self.stack)

#         # Pages
#         self.page_home = self._build_page("Welcome Home", "This is the home page.")
#         self.page_dashboard = self._build_dashboard_page(username)
#         self.page_ai = self._build_page("AI Training", "Training panel placeholder.")
#         self.page_eval = self._build_page("Evaluation", "Evaluation results placeholder.")
#         self.page_task = self._build_page("Select Task", "Task selection placeholder.")

#         self.stack.addWidget(self.page_home)       # index 0
#         self.stack.addWidget(self.page_dashboard)  # index 1
#         self.stack.addWidget(self.page_ai)         # index 2
#         self.stack.addWidget(self.page_eval)       # index 3
#         self.stack.addWidget(self.page_task)       # index 4

#         # Button navigation
#         btn_home.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_home))
#         btn_dashboard.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_dashboard))
#         btn_ai.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_ai))
#         btn_eval.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_eval))
#         btn_task.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_task))
#         btn_exit.clicked.connect(QApplication.quit)

#         # Default page
#         self.stack.setCurrentWidget(self.page_home)

#     def _build_page(self, title: str, content: str) -> QWidget:
#         """Simple placeholder page"""
#         page = QWidget()
#         layout = QVBoxLayout(page)
#         lbl_title = QLabel(title)
#         lbl_title.setFont(QFont("Helvetica", 18, QFont.Bold))
#         layout.addWidget(lbl_title, alignment=Qt.AlignTop | Qt.AlignLeft)

#         lbl_content = QLabel(content)
#         lbl_content.setFont(QFont("Helvetica", 13))
#         layout.addWidget(lbl_content, alignment=Qt.AlignCenter)
#         return page

#     def _build_dashboard_page(self, username: str) -> QWidget:
#         """Real dashboard page with robot + camera + logs"""
#         page = QWidget()
#         layout = QVBoxLayout(page)

#         # Topbar
#         topbar = QFrame()
#         topbar.setObjectName("Topbar")
#         topbar.setFixedHeight(60)
#         top_layout = QHBoxLayout(topbar)
#         top_layout.setContentsMargins(20, 0, 20, 0)

#         self.status = QLabel("Robot Status: Disconnected")
#         self.status.setFont(QFont("Helvetica", 13))
#         top_layout.addWidget(self.status, alignment=Qt.AlignVCenter | Qt.AlignLeft)
#         top_layout.addStretch(1)

#         lbl_user = QLabel(f"👤 {username}")
#         lbl_user.setFont(QFont("Helvetica", 12))
#         top_layout.addWidget(lbl_user, alignment=Qt.AlignVCenter | Qt.AlignRight)
#         layout.addWidget(topbar)

#         # Robot connect button
#         btn_connect = QPushButton("Connect to Robot")
#         btn_connect.setObjectName("PrimaryButton")
#         btn_connect.setMinimumHeight(36)
#         btn_connect.clicked.connect(lambda: self.status.setText("Robot Status: ✅ Connected"))
#         layout.addWidget(btn_connect, alignment=Qt.AlignLeft)

#         # Camera controls
#         row = QHBoxLayout()
#         lbl_port = QLabel("Camera Port:")
#         row.addWidget(lbl_port)

#         self.cam_combo = QComboBox()
#         for idx in detect_cameras(5):   # scan up to 5 ports
#             self.cam_combo.addItem(f"Camera {idx}", idx)   # store index as userData

#         if self.cam_combo.count() == 0:
#             self.cam_combo.addItem("No camera found", -1)

#         row.addWidget(self.cam_combo)
#         row.addStretch(1)

#         self.btn_start = QPushButton("Start Camera")
#         self.btn_stop = QPushButton("Stop Camera")
#         self.btn_stop.setEnabled(False)
#         self.btn_start.clicked.connect(self._start_camera)
#         self.btn_stop.clicked.connect(self._stop_camera)
#         row.addWidget(self.btn_start)
#         row.addWidget(self.btn_stop)
#         layout.addLayout(row)

#         # Live preview
#         self.preview = QLabel("Live Camera Preview")
#         self.preview.setAlignment(Qt.AlignCenter)
#         self.preview.setMinimumHeight(360)
#         self.preview.setStyleSheet("background:#0E1D3A; color:white; border-radius:12px;")
#         layout.addWidget(self.preview)

#         # Log panel
#         self.log = QTextEdit()
#         self.log.setReadOnly(True)
#         self.log.setPlaceholderText("Detection log...")
#         self.log.setMinimumHeight(120)
#         layout.addWidget(self.log)

#         return page

#     # === Camera Methods ===
#     def _start_camera(self):
#         port = self.cam_combo.currentData()   # get the userData (camera index) not the text
#         if port == -1 or port is None:
#             self.log.append("[ERROR] No valid camera selected")
#             return

#         self.cap = cv2.VideoCapture(port)


#         self.timer = QTimer()
#         self.timer.timeout.connect(self._update_frame)
#         self.timer.start(30)
#         self.btn_start.setEnabled(False)
#         self.btn_stop.setEnabled(True)
#         self.log.append(f"[INFO] Started camera on port {port}")

#     def _update_frame(self):
#         ret, frame = self.cap.read()
#         if not ret:
#             return
#         frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         h, w, ch = frame.shape
#         qimg = QImage(frame.data, w, h, ch * w, QImage.Format_RGB888)
#         self.preview.setPixmap(QPixmap.fromImage(qimg).scaled(
#             self.preview.width(), self.preview.height(), Qt.KeepAspectRatio))

#     def _stop_camera(self):
#         if hasattr(self, "timer"):
#             self.timer.stop()
#         if hasattr(self, "cap"):
#             self.cap.release()
#         self.preview.setText("Live Camera Preview")
#         self.btn_start.setEnabled(True)
#         self.btn_stop.setEnabled(False)
#         self.log.append("[INFO] Camera stopped")

class DashboardWindow(QWidget):
    def __init__(self, username: str, settings: QSettings) -> None:
        super().__init__()
        self.settings = settings
        self.setWindowTitle("SO-101 Dashboard")
        self.setObjectName("Root")
        self.setMinimumSize(1200, 750)

        # === Root Layout: Sidebar + Main ===
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # === Sidebar ===
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(16, 24, 16, 24)
        side_layout.setSpacing(20)

        # Company Logo
        logo_label = QLabel()
        pix_logo = QPixmap(str(ASSETS_DIR / "CEVA_Logo_Blue_HR.jpg"))
        if not pix_logo.isNull():
            logo_label.setPixmap(pix_logo.scaledToWidth(160, Qt.SmoothTransformation))
        logo_label.setAlignment(Qt.AlignCenter)
        side_layout.addWidget(logo_label)

        # Sidebar buttons
        btn_home = QPushButton("Home")
        btn_dashboard = QPushButton("Dashboard")
        btn_ai = QPushButton("AI Training")
        btn_eval = QPushButton("Evaluation")
        btn_task = QPushButton("Select Task")
        btn_exit = QPushButton("Exit")

        for b in (btn_home, btn_dashboard, btn_ai, btn_eval, btn_task, btn_exit):
            b.setMinimumHeight(40)
            b.setObjectName("SidebarButton")
            side_layout.addWidget(b)

        side_layout.addStretch(1)
        root_layout.addWidget(sidebar)

        # === Main Area (stacked pages) ===
        self.stack = QStackedWidget()
        root_layout.addWidget(self.stack, stretch=1)

        # Pages
        self.page_home = self._build_page("Welcome Home", "This is the home page.")
        self.page_dashboard = self._build_dashboard_page(username)
        self.page_ai = self._build_page("AI Training", "Training panel placeholder.")
        self.page_eval = self._build_page("Evaluation", "Evaluation results placeholder.")
        self.page_task = self._build_page("Select Task", "Task selection placeholder.")

        self.stack.addWidget(self.page_home)       # index 0
        self.stack.addWidget(self.page_dashboard)  # index 1
        self.stack.addWidget(self.page_ai)         # index 2
        self.stack.addWidget(self.page_eval)       # index 3
        self.stack.addWidget(self.page_task)       # index 4

        # Button navigation
        btn_home.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_home))
        btn_dashboard.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_dashboard))
        btn_ai.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_ai))
        btn_eval.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_eval))
        btn_task.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_task))
        btn_exit.clicked.connect(QApplication.quit)

        # Default page
        self.stack.setCurrentWidget(self.page_home)

    def _build_page(self, title: str, content: str) -> QWidget:
        """Simple placeholder page"""
        page = QWidget()
        layout = QVBoxLayout(page)
        lbl_title = QLabel(title)
        lbl_title.setFont(QFont("Helvetica", 18, QFont.Bold))
        layout.addWidget(lbl_title, alignment=Qt.AlignTop | Qt.AlignLeft)

        lbl_content = QLabel(content)
        lbl_content.setFont(QFont("Helvetica", 13))
        layout.addWidget(lbl_content, alignment=Qt.AlignCenter)
        return page

    def _build_dashboard_page(self, username: str) -> QWidget:
        """Dashboard with topbar + grid cards"""
        page = QWidget()
        main_layout = QVBoxLayout(page)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        # --- Topbar ---
        topbar = QFrame()
        topbar.setObjectName("Topbar")
        topbar.setFixedHeight(50)
        top_layout = QHBoxLayout(topbar)
        top_layout.setContentsMargins(20, 0, 20, 0)

        self.status = QLabel("Robot Status: Disconnected")
        self.status.setObjectName("Status")
        self.status.setFont(QFont("Helvetica", 12))
        top_layout.addWidget(self.status, alignment=Qt.AlignVCenter | Qt.AlignLeft)
        top_layout.addStretch(1)

        # Mode toggle
        self.mode_btn = QPushButton("Mode: Simulation")
        self.mode_btn.setObjectName("ModeToggle")
        self.mode_btn.setCheckable(True)
        self.mode_btn.toggled.connect(self._toggle_mode)
        top_layout.addWidget(self.mode_btn, alignment=Qt.AlignRight)

        # Username
        lbl_user = QLabel(f"👤 {username}")
        lbl_user.setFont(QFont("Helvetica", 12))
        top_layout.addWidget(lbl_user, alignment=Qt.AlignRight)

        main_layout.addWidget(topbar)

        # --- Dashboard Grid (2x2 + camera bottom) ---
        grid = QGridLayout()
        grid.setSpacing(12)

        # Placeholder cards
        self.card_urdu = self._make_card("🧾 Urdu Viewer")
        self.card_joint = self._make_card("🤖 Joint States")
        self.card_extra = self._make_card("📊 Placeholder Panel")
        self.card_camera = self._make_card("📷 Live Camera Preview", large=True)

        grid.addWidget(self.card_urdu, 0, 0)
        grid.addWidget(self.card_joint, 0, 1)
        grid.addWidget(self.card_extra, 1, 1)
        grid.addWidget(self.card_camera, 1, 0)

        main_layout.addLayout(grid)
        return page

    # === Helpers ===
    def _toggle_mode(self, checked: bool) -> None:
        if checked:
            self.mode_btn.setText("Mode: Real Robot")
        else:
            self.mode_btn.setText("Mode: Simulation")

    def _make_card(self, title: str, action=None, large: bool = False) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background: white; border-radius: 12px;")
        layout = QVBoxLayout(card)

        # Card title
        lbl = QLabel(title)
        lbl.setFont(QFont("Helvetica", 14, QFont.Bold))
        layout.addWidget(lbl, alignment=Qt.AlignTop | Qt.AlignLeft)

        if "Camera" in title:
            # Camera selector
            row = QHBoxLayout()
            self.cam_combo = QComboBox()
            for idx in detect_cameras(5):
                self.cam_combo.addItem(f"Camera {idx}", idx)
            if self.cam_combo.count() == 0:
                self.cam_combo.addItem("No camera found", -1)
            row.addWidget(QLabel("Port:"))
            row.addWidget(self.cam_combo)
            layout.addLayout(row)

            # Buttons
            btn_row = QHBoxLayout()
            self.btn_start = QPushButton("Start")
            self.btn_stop = QPushButton("Stop")
            self.btn_stop.setEnabled(False)
            btn_row.addWidget(self.btn_start)
            btn_row.addWidget(self.btn_stop)
            layout.addLayout(btn_row)

            # Live preview
            self.preview = QLabel("Live Camera Preview")
            self.preview.setAlignment(Qt.AlignCenter)
            self.preview.setMinimumHeight(240 if large else 180)
            self.preview.setObjectName("CameraPreview")
            layout.addWidget(self.preview)

            # Connect signals
            self.btn_start.clicked.connect(self._start_camera)
            self.btn_stop.clicked.connect(self._stop_camera)

        if action:
            btn = QPushButton("Open")
            btn.clicked.connect(action)
            layout.addWidget(btn, alignment=Qt.AlignCenter)

        if large:
            card.setMinimumHeight(300)
        else:
            card.setMinimumHeight(200)

        return card


    # === Camera Methods ===
    def _start_camera(self):
        port = self.cam_combo.currentData()
        if port == -1:
            QMessageBox.warning(self, "Camera", "No valid camera selected")
            return
        self.cap = cv2.VideoCapture(port)
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)
        self.timer.start(30)
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

    def _update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame.shape
        qimg = QImage(frame.data, w, h, ch * w, QImage.Format_RGB888)
        self.preview.setPixmap(QPixmap.fromImage(qimg).scaled(
            self.preview.width(), self.preview.height(), Qt.KeepAspectRatio))

    def _stop_camera(self):
        if hasattr(self, "timer"):
            self.timer.stop()
        if hasattr(self, "cap"):
            self.cap.release()
        self.preview.setText("Live Camera Preview")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)


class LoginWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.settings = QSettings("CEVA", "SO101")
        self.setWindowTitle("SO-101 Login")
        self.setObjectName("Root")
        self.setMinimumSize(520, 580)
        self.setWindowIcon(QIcon())
        apply_theme(self)
        self._users = load_users()
        self._build_ui()
        self._center_on_screen()
        self._auto_login()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 48, 40, 40)
        layout.setSpacing(20)

        card = QFrame(self)
        card.setObjectName("Card")
        card.setFrameShape(QFrame.StyledPanel)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 32, 32, 28)
        card_layout.setSpacing(18)

        logo = QLabel(card)
        logo.setObjectName("Logo")
        logo.setAlignment(Qt.AlignCenter)
        pix = QPixmap(str(ASSETS_DIR / "CEVA_Logo_Blue_HR.jpg"))
        if not pix.isNull():
            logo.setPixmap(pix.scaledToWidth(360, Qt.SmoothTransformation))
        card_layout.addWidget(logo)

        title = QLabel("Login to SO-101", card)
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Helvetica", 18, QFont.DemiBold))
        card_layout.addWidget(title)

        self.username = QLineEdit(card)
        self.username.setObjectName("Field")
        self.username.setPlaceholderText("Username")
        self.username.setClearButtonEnabled(True)
        card_layout.addWidget(self.username)

        self.password = QLineEdit(card)
        self.password.setObjectName("Field")
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setClearButtonEnabled(True)
        card_layout.addWidget(self.password)

        # Remember row (no theme toggle)
        row = QHBoxLayout()
        self.remember = QCheckBox("Remember me")
        row.addWidget(self.remember)
        row.addStretch(1)
        card_layout.addLayout(row)

        # Buttons: big Login, smaller Sign up below
        self.login_btn = QPushButton("Login", card)
        self.login_btn.setObjectName("PrimaryButton")
        self.login_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.login_btn.setMinimumHeight(48)
        self.login_btn.clicked.connect(self._on_login)
        card_layout.addWidget(self.login_btn)

        self.sign_btn = QPushButton("Sign up", card)
        self.sign_btn.setFlat(True)
        self.sign_btn.setMinimumHeight(36)
        self.sign_btn.clicked.connect(self._on_signup)
        card_layout.addWidget(self.sign_btn, alignment=Qt.AlignHCenter)

        footer = QLabel("Powered by CEVA Robotics", card)
        footer.setObjectName("Footer")
        footer.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(footer)

        layout.addWidget(card, alignment=Qt.AlignCenter)


    def _center_on_screen(self) -> None:
        geom = self.frameGeometry()
        center = self.screen().availableGeometry().center()
        geom.moveCenter(center)
        self.move(geom.topLeft())

    def _auto_login(self) -> None:
        auto_user = self.settings.value("auto_login_user", "")
        if auto_user and auto_user in self._users:
            self._open_dashboard(auto_user)

    def _on_signup(self) -> None:
        dlg = SignupDialog(self._users, self)
        if dlg.exec() == QDialog.Accepted:
            self._users = load_users()

    def _on_login(self) -> None:
        user = self.username.text().strip()
        pwd = self.password.text()
        if not user or not pwd:
            QMessageBox.warning(self, "Login", "Please enter username and password.")
            return
        if self._users.get(user) == hash_password(pwd):
            if self.remember.isChecked():
                self.settings.setValue("auto_login_user", user)
            else:
                self.settings.remove("auto_login_user")
            self._open_dashboard(user)
        else:
            QMessageBox.critical(self, "Login Failed", "Invalid credentials.")

    def _open_dashboard(self, user: str) -> None:
        self.hide()
        self._dash = DashboardWindow(user, self.settings)
        apply_theme(self._dash)
        self._dash.show()


def main() -> None:
    import sys
    ensure_default_users_file()
    app = QApplication(sys.argv)
    win = LoginWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
