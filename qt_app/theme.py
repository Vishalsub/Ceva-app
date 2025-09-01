from pathlib import Path
import sys
from urdfpy import URDF
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QColor, QFont, QVector3D, QQuaternion, QIcon
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QSlider, QFrame
)
from PyQt6.Qt3DCore import QEntity, QTransform
from PyQt6.Qt3DExtras import Qt3DWindow, QCuboidMesh, QPhongMaterial, QOrbitCameraController
from PyQt6.Qt3DRender import QMesh


URDF_PATH = "/Users/vishal/Documents/Projects/GUI/urdf/SO-ARM100/Simulation/SO101/so101_new_calib.urdf"


# --- URDF Viewer ---
class UrdfViewerCard(QFrame):
    def __init__(self, urdf_path=URDF_PATH):
        super().__init__()
        self.setStyleSheet("background:white; border-radius:12px;")
        layout = QVBoxLayout(self)

        lbl = QLabel("🧾 URDF Viewer")
        lbl.setFont(QFont("Helvetica", 14, QFont.Weight.Bold))
        layout.addWidget(lbl)

        # Load URDF
        self.urdf = URDF.load(urdf_path)
        self.link_entities = {}  # map link name → QEntity

        # Qt3D window container
        self.view = Qt3DWindow()
        self.view.defaultFrameGraph().setClearColor(QColor("#001A4B"))
        container = QWidget.createWindowContainer(self.view)
        container.setMinimumHeight(300)
        layout.addWidget(container)

        # Scene root
        self.root = QEntity()
        self.view.setRootEntity(self.root)

        # Camera setup
        cam = self.view.camera()
        cam.lens().setPerspectiveProjection(45.0, 16/9, 0.1, 1000.0)
        cam.setPosition(QVector3D(2, 2, 2))
        cam.setViewCenter(QVector3D(0, 0, 0))

        # Orbit camera controller
        cam_ctrl = QOrbitCameraController(self.root)
        cam_ctrl.setLinearSpeed(5)
        cam_ctrl.setLookSpeed(90)
        cam_ctrl.setCamera(cam)

        # Load links (visuals or cubes as placeholder)
        mat = QPhongMaterial(self.root)
        for link in self.urdf.links:
            entity = QEntity(self.root)
            if link.visuals and link.visuals[0].geometry.mesh is not None:
                mesh_file = link.visuals[0].geometry.mesh.filename
                mesh = QMesh()
                mesh.setSource(QUrl.fromLocalFile(str(mesh_file)))
                entity.addComponent(mesh)
            else:
                # fallback cube if no mesh
                mesh = QCuboidMesh()
                entity.addComponent(mesh)
            entity.addComponent(mat)
            self.link_entities[link.name] = entity


# --- Joint Control Card ---
class JointControlCard(QFrame):
    def __init__(self, viewer: UrdfViewerCard):
        super().__init__()
        self.viewer = viewer
        self.setStyleSheet("background:white; border-radius:12px;")
        layout = QVBoxLayout(self)

        lbl = QLabel("🤖 Joint Controls")
        lbl.setFont(QFont("Helvetica", 14, QFont.Weight.Bold))
        layout.addWidget(lbl)

        # Use first 2 joints for demo
        for joint in viewer.urdf.actuated_joints[:2]:
            row_lbl = QLabel(joint.name)
            layout.addWidget(row_lbl)

            slider = QSlider(Qt.Orientation.Horizontal)
            lo = int(joint.limit.lower * 100) if joint.limit else -314
            hi = int(joint.limit.upper * 100) if joint.limit else 314
            slider.setRange(lo, hi)
            slider.setValue(0)
            slider.valueChanged.connect(
                lambda val, j=joint: self.set_joint_angle(j, val/100.0)
            )
            layout.addWidget(slider)

    def set_joint_angle(self, joint, angle):
        # For now, apply rotation around Z axis to the link entity
        if joint.child not in self.viewer.link_entities:
            return
        entity = self.viewer.link_entities[joint.child]
        tr = QTransform()
        q = QQuaternion.fromAxisAndAngle(0, 0, 1, angle * 180 / 3.14159)
        tr.setRotation(q)
        entity.addComponent(tr)


# --- Test Main Window ---
def main():
    app = QApplication(sys.argv)
    win = QWidget()
    win.setWindowTitle("SO-101 URDF Viewer Test")
    win.setMinimumSize(1200, 700)
    layout = QVBoxLayout(win)

    viewer = UrdfViewerCard(URDF_PATH)
    controls = JointControlCard(viewer)

    layout.addWidget(viewer)
    layout.addWidget(controls)

    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
