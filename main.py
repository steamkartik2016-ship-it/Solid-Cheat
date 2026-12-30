
import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
    QStackedWidget, QLineEdit, QScrollArea, QProgressBar,
    QSlider, QCheckBox, QComboBox
)

APP_NAME = "NOVA"

SKINS = [
    ("Peely", "🍌", "Legendary"),
    ("Midas", "👑", "Legendary"),
    ("Drift", "🦊", "Epic"),
    ("Raven", "🐦‍⬛", "Epic"),
    ("Cuddle Team Leader", "🐻", "Epic"),
    ("Fishstick", "🐟", "Rare"),
    ("Aura", "✨", "Uncommon"),
    ("Lynx", "🐈", "Legendary"),
    ("Meowscles", "🐱", "Epic"),
    ("Jonesy", "🧑", "Uncommon"),
    ("Skull Trooper", "💀", "Epic"),
    ("Ruby", "💎", "Rare"),
    ("Omega", "🤖", "Legendary"),
    ("Kit", "🐾", "Epic"),
    ("Ragnarok", "❄️", "Legendary"),
    ("Dynamo", "🥊", "Rare"),
]

STYLE = """
QMainWindow, QWidget#root {
    background: #0b0d15;
    color: #f4f4fb;
    font-family: 'Segoe UI';
}

QFrame#sidebar {
    background: #101320;
    border: 1px solid #20263a;
    border-radius: 18px;
}

QFrame#panel {
    background: #121726;
    border: 1px solid #252d44;
    border-radius: 16px;
}

QLabel { color: #f1f2fa; }
QLabel#muted { color: #929bb5; }

QLabel#brand {
    font-size: 23px;
    font-weight: 800;
    letter-spacing: 3px;
    color: #c4a7ff;
}

QLabel#section {
    font-size: 22px;
    font-weight: 750;
}

QPushButton {
    background: #1b2235;
    color: #e9e7f5;
    border: 1px solid #303a56;
    border-radius: 10px;
    padding: 10px 14px;
    font-weight: 600;
}

QPushButton:hover {
    background: #292443;
    border-color: #9771e8;
}

QPushButton:checked {
    background: #6e4bc4;
    border-color: #a88aff;
    color: white;
}

QPushButton#primary {
    background: #8057dc;
    border: 1px solid #a98bff;
    color: white;
    padding: 12px 18px;
}

QPushButton#primary:hover {
    background: #966ff0;
}

QLineEdit, QComboBox {
    background: #0d1220;
    color: white;
    border: 1px solid #303a56;
    border-radius: 9px;
    padding: 9px;
}

QCheckBox {
    spacing: 10px;
    color: #e8e9f4;
    padding: 7px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
}

QProgressBar {
    background: #090d18;
    border: 1px solid #303a56;
    border-radius: 8px;
    text-align: center;
    color: white;
    height: 16px;
}

QProgressBar::chunk {
    background: #9870ef;
    border-radius: 7px;
}

QSlider::groove:horizontal {
    height: 6px;
    background: #30364b;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #b99aff;
    width: 16px;
    margin: -6px 0;
    border-radius: 8px;
}

QScrollArea {
    border: none;
    background: transparent;
}
"""


class SkinCard(QFrame):

    def __init__(self, name, emoji, rarity, clicked):
        super().__init__()

        self.setObjectName("panel")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.name = name
        self.clicked = clicked
        self.setMinimumSize(145, 155)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(5)

        art = QLabel(emoji)
        art.setAlignment(Qt.AlignmentFlag.AlignCenter)
        art.setStyleSheet("""
            font-size: 44px;
            background: #26213e;
            border-radius: 12px;
            padding: 12px;
        """)

        title = QLabel(name)
        title.setStyleSheet("font-weight:700;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        tag = QLabel(rarity.upper())
        tag.setObjectName("muted")
        tag.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tag.setStyleSheet("font-size:9px; letter-spacing:1px;")

        layout.addWidget(art)
        layout.addWidget(title)
        layout.addWidget(tag)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked(self.name)


class FeatureTile(QFrame):

    def __init__(self, title, subtitle, parent=None):
        super().__init__(parent)

        self.setObjectName("panel")

        row = QHBoxLayout(self)
        row.setContentsMargins(14, 12, 14, 12)

        info = QVBoxLayout()

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "font-weight:700; font-size:14px;"
        )

        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("muted")
        subtitle_label.setStyleSheet("font-size:11px;")

        info.addWidget(title_label)
        info.addWidget(subtitle_label)

        row.addLayout(info, 1)

        self.toggle = QCheckBox()
        row.addWidget(self.toggle)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("NOVA")
        self.resize(1050, 720)
        self.setMinimumSize(850, 600)

        self.selected_skin = "Peely"
        self.swap_skin = "Midas"
        self.progress_value = 0
        self.drag_pos = None

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        outer = QHBoxLayout(root)
        outer.setContentsMargins(18, 18, 18, 18)
        outer.setSpacing(16)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(190)

        side = QVBoxLayout(sidebar)
        side.setContentsMargins(14, 20, 14, 16)
        side.setSpacing(12)

        brand = QLabel("NOVA")
        brand.setObjectName("brand")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side.addWidget(brand)

        sub = QLabel("GAMING CONTROL")
        sub.setObjectName("muted")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet("font-size:9px; letter-spacing:2px;")
        side.addWidget(sub)

        side.addSpacing(18)

        self.nav_buttons = []

        for label, page in [
            ("◈  Skin Studio", 0),
            ("⌁  Features", 1),
            ("⚙  Settings", 2)
        ]:
            button = QPushButton(label)
            button.setCheckable(True)
            button.setMinimumHeight(44)

            button.clicked.connect(
                lambda checked=False, p=page: self.show_page(p)
            )

            side.addWidget(button)
            self.nav_buttons.append(button)

        side.addStretch()

        status = QLabel("●  SESSION READY")
        status.setStyleSheet(
            "color:#8bd8b0; font-size:10px; letter-spacing:1px;"
        )
        side.addWidget(status)

        version = QLabel("NOVA  •  BUILD 1.0")
        version.setObjectName("muted")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side.addWidget(version)

        # FIX: Add the sidebar widget, not its layout.
        outer.addWidget(sidebar)

        self.pages = QStackedWidget()
        outer.addWidget(self.pages, 1)

        self.pages.addWidget(self.make_skins_page())
        self.pages.addWidget(self.make_features_page())
        self.pages.addWidget(self.make_settings_page())

        self.show_page(0)

    def panel(self):
        frame = QFrame()
        frame.setObjectName("panel")
        return frame

    def heading(self, title, subtitle):
        box = QVBoxLayout()

        title_label = QLabel(title)
        title_label.setObjectName("section")

        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("muted")

        box.addWidget(title_label)
        box.addWidget(subtitle_label)

        return box

    # SKIN STUDIO

    def make_skins_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(14)

        top = QHBoxLayout()

        top.addLayout(
            self.heading(
                "Skin Studio",
                "Browse cosmetics and create a swap preview."
            )
        )

        top.addStretch()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search skins...")
        self.search.setFixedWidth(220)
        self.search.textChanged.connect(self.populate_skins)

        top.addWidget(self.search)
        layout.addLayout(top)

        swap = self.panel()
        sl = QHBoxLayout(swap)
        sl.setContentsMargins(18, 14, 18, 14)

        left = QVBoxLayout()

        title = QLabel("SWAP PREVIEW")
        title.setStyleSheet(
            "font-size:10px; color:#a99acb; letter-spacing:2px;"
        )

        self.swap_label = QLabel("Peely  →  Midas")
        self.swap_label.setStyleSheet(
            "font-size:19px; font-weight:750;"
        )

        self.swap_hint = QLabel(
            "Choose a cosmetic to update the preview."
        )
        self.swap_hint.setObjectName("muted")

        left.addWidget(title)
        left.addWidget(self.swap_label)
        left.addWidget(self.swap_hint)

        sl.addLayout(left, 1)

        self.done_button = QPushButton("Done  →")
        self.done_button.setObjectName("primary")
        self.done_button.clicked.connect(self.start_progress)

        sl.addWidget(self.done_button)
        layout.addWidget(swap)

        self.progress_panel = self.panel()
        pl = QVBoxLayout(self.progress_panel)

        row = QHBoxLayout()

        self.progress_title = QLabel("Preparing preview")
        self.progress_title.setObjectName("muted")

        self.progress_num = QLabel("0%")

        row.addWidget(self.progress_title)
        row.addStretch()
        row.addWidget(self.progress_num)

        pl.addLayout(row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        pl.addWidget(self.progress)

        self.progress_panel.hide()
        layout.addWidget(self.progress_panel)

        self.skin_scroll = QScrollArea()
        self.skin_scroll.setWidgetResizable(True)

        self.skin_content = QWidget()
        self.skin_grid = QGridLayout(self.skin_content)
        self.skin_grid.setSpacing(12)

        self.skin_scroll.setWidget(self.skin_content)
        layout.addWidget(self.skin_scroll, 1)

        self.populate_skins()

        return page

    def populate_skins(self):

        while self.skin_grid.count():
            item = self.skin_grid.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        query = self.search.text().lower()

        visible = [
            skin for skin in SKINS
            if query in skin[0].lower()
        ]

        for i, (name, emoji, rarity) in enumerate(visible):

            card = SkinCard(
                name,
                emoji,
                rarity,
                self.choose_skin
            )

            self.skin_grid.addWidget(
                card,
                i // 4,
                i % 4
            )

        self.skin_grid.setRowStretch(
            (len(visible) + 3) // 4,
            1
        )

    def choose_skin(self, name):

        if name == self.selected_skin:
            return

        self.swap_skin = name

        self.swap_label.setText(
            f"{self.selected_skin}  →  {self.swap_skin}"
        )

        self.swap_hint.setText(
            f"Preview selected: {name}"
        )

    def start_progress(self):

        self.done_button.setEnabled(False)
        self.progress_panel.show()

        self.progress_value = 0
        self.progress.setValue(0)

        self.progress_title.setText(
            "Preparing visual preview..."
        )

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance_progress)
        self.timer.start(24)

    def advance_progress(self):

        self.progress_value = min(
            100,
            self.progress_value + 1
        )

        self.progress.setValue(self.progress_value)

        self.progress_num.setText(
            f"{self.progress_value}%"
        )

        if self.progress_value >= 100:

            self.timer.stop()

            self.progress_title.setText(
                "Preview complete"
            )

            self.done_button.setEnabled(True)

    # FEATURES

    def make_features_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(14)

        layout.addLayout(
            self.heading(
                "Feature Lab",
                "Interactive visual demonstration controls."
            )
        )

        note = self.panel()
        nl = QVBoxLayout(note)

        label = QLabel("VISUAL SANDBOX")
        label.setStyleSheet(
            "color:#c5aaff; font-weight:800; letter-spacing:2px;"
        )

        description = QLabel(
            "These switches only change the demo interface. "
            "They do not control Fortnite gameplay."
        )
        description.setObjectName("muted")
        description.setWordWrap(True)

        nl.addWidget(label)
        nl.addWidget(description)

        layout.addWidget(note)

        grid_widget = QWidget()
        grid = QGridLayout(grid_widget)
        grid.setSpacing(12)

        features = [
            ("Aim Assist Preview", "Reticle animation demo"),
            ("ESP Overlay Preview", "Sample visual labels"),
            ("Flight Mode Preview", "Movement indicator demo"),
            ("Speed Preview", "Visual speed meter"),
            ("Recoil Control Preview", "Static reticle demo"),
            ("Radar Preview", "Decorative radar display")
        ]

        self.feature_toggles = []

        for i, (title, subtitle) in enumerate(features):

            tile = FeatureTile(title, subtitle)

            grid.addWidget(
                tile,
                i // 2,
                i % 2
            )

            self.feature_toggles.append(tile.toggle)

        layout.addWidget(grid_widget)

        meters = self.panel()
        ml = QVBoxLayout(meters)

        ml.addWidget(QLabel("DEMO TUNING"))

        self.aim_slider = self.add_slider(
            ml, "Aim animation", 65
        )

        self.speed_slider = self.add_slider(
            ml, "Movement indicator", 35
        )

        layout.addWidget(meters)
        layout.addStretch()

        return page

    def add_slider(self, layout, name, value):

        row = QHBoxLayout()

        label = QLabel(name)
        label.setObjectName("muted")

        value_label = QLabel(str(value))

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 100)
        slider.setValue(value)

        slider.valueChanged.connect(
            lambda v: value_label.setText(str(v))
        )

        row.addWidget(label)
        row.addStretch()
        row.addWidget(value_label)

        layout.addLayout(row)
        layout.addWidget(slider)

        return slider

    # SETTINGS

    def make_settings_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(14)

        layout.addLayout(
            self.heading(
                "Settings",
                "Customize the NOVA desktop experience."
            )
        )

        window = self.panel()
        wl = QVBoxLayout(window)

        wl.addWidget(QLabel("WINDOW"))

        self.topmost = QCheckBox(
            "Keep window always on top"
        )
        self.topmost.setChecked(True)

        self.topmost.toggled.connect(
            self.set_always_on_top
        )

        wl.addWidget(self.topmost)

        self.opacity_label = QLabel(
            "Window opacity 100%"
        )
        self.opacity_label.setObjectName("muted")

        wl.addWidget(self.opacity_label)

        opacity = QSlider(Qt.Orientation.Horizontal)
        opacity.setRange(70, 100)
        opacity.setValue(100)

        opacity.valueChanged.connect(self.set_opacity)

        wl.addWidget(opacity)
        layout.addWidget(window)

        appearance = self.panel()
        al = QVBoxLayout(appearance)

        al.addWidget(QLabel("APPEARANCE"))
        al.addWidget(QLabel("Accent preset"))

        self.accent = QComboBox()
        self.accent.addItems([
            "Violet",
            "Ocean",
            "Emerald"
        ])

        al.addWidget(self.accent)

        self.animations = QCheckBox(
            "Enable interface animations"
        )
        self.animations.setChecked(True)

        al.addWidget(self.animations)

        layout.addWidget(appearance)

        about = self.panel()
        ab = QVBoxLayout(about)

        ab.addWidget(QLabel("ABOUT NOVA"))

        description = QLabel(
            "NOVA is a standalone visual showcase. "
            "It does not connect to Fortnite or modify game files."
        )

        description.setObjectName("muted")
        description.setWordWrap(True)

        ab.addWidget(description)

        layout.addWidget(about)
        layout.addStretch()

        return page

    def set_always_on_top(self, enabled):

        self.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint,
            enabled
        )

        self.show()

    def set_opacity(self, value):

        self.setWindowOpacity(value / 100)

        self.opacity_label.setText(
            f"Window opacity {value}%"
        )

    # NAVIGATION

    def show_page(self, index):

        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

    # WINDOW DRAGGING

    def mousePressEvent(self, event):

        if (
            event.button() == Qt.MouseButton.LeftButton
            and event.position().y() < 42
        ):
            self.drag_pos = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):

        if (
            self.drag_pos
            and event.buttons() & Qt.MouseButton.LeftButton
        ):
            self.move(
                event.globalPosition().toPoint()
                - self.drag_pos
            )

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):

        self.drag_pos = None
        super().mouseReleaseEvent(event)


if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
