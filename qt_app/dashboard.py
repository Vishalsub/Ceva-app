import cv2
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox, QFrame, QStackedWidget
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QFont, QPixmap, QImage

def detect_cameras(max_test=5):
    available = []
    for i in range(max_test):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available.append(i)
            cap.release()
    return available

class DashboardWindow(QWidget):
    def __init__(self, username, settings):
        super().__init__()
        self.settings = settings
        self.setWindowTitle("SO-101 Dashboard")
        self.setMinimumSize(1100, 700)

        root_layout = QHBoxLayout(self)
        self.stack = QStackedWidget()
        root_layout.addWidget(self._build_sidebar())
        root_layout.addWidget(self.stack)

        self.page_dashboard = self._build_dashboard_page(username)
        self.stack.addWidget(self.page_dashboard)
        self.stack.setCurrentWidget(self.page_dashboard)

    def _build_sidebar(self):
        sidebar = QFrame()
        side_layout = QVBoxLayout(sidebar)
        for name in ["Home", "Dashboard", "AI Training", "Evaluation", "Select Task", "Exit"]:
            btn = QPushButton(name)
            side_layout.addWidget(btn)
        return sidebar

    def _build_dashboard_page(self, username):
        page = QWidget()
        layout = QVBoxLayout(page)

        # Topbar
        topbar = QFrame()
        top_layout = QHBoxLayout(topbar)
        self.status = QLabel("Robot Status: Disconnected")
        top_layout.addWidget(self.status)
        lbl_user = QLabel(f"👤 {username}")
        top_layout.addWidget(lbl_user)
        layout.addWidget(topbar)

        # Camera controls
        row = QHBoxLayout()
        self.cam_combo = QComboBox()
        for idx in detect_cameras():
            self.cam_combo.addItem(f"Camera {idx}", idx)
        row.addWidget(self.cam_combo)
        self.btn_start = QPushButton("Start Camera")
        self.btn_stop = QPushButton("Stop Camera")
        self.btn_stop.setEnabled(False)
        self.btn_start.clicked.connect(self._start_camera)
        self.btn_stop.clicked.connect(self._stop_camera)
        row.addWidget(self.btn_start)
        row.addWidget(self.btn_stop)
        layout.addLayout(row)

        # Preview
        self.preview = QLabel("Live Camera Preview")
        self.preview.setMinimumHeight(360)
        layout.addWidget(self.preview)

        # Log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        return page

    def _start_camera(self):
        port = self.cam_combo.currentData()
        if port is None:
            self.log.append("[ERROR] No valid camera selected")
            return
        self.cap = cv2.VideoCapture(port)
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)
        self.timer.start(30)
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.log.append(f"[INFO] Started camera {port}")

    def _update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame.shape
        qimg = QImage(frame.data, w, h, ch * w, QImage.Format_RGB888)
        self.preview.setPixmap(QPixmap.fromImage(qimg))

    def _stop_camera(self):
        if hasattr(self, "timer"):
            self.timer.stop()
        if hasattr(self, "cap"):
            self.cap.release()
        self.preview.setText("Live Camera Preview")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.log.append("[INFO] Camera stopped")
