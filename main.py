
import sys
from PySide6.QtCore import Qt, QTimer, QThread, Signal, QUrl, QPropertyAnimation
from PySide6.QtGui import QPixmap
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
    QStackedWidget, QLineEdit, QScrollArea, QProgressBar,
    QSlider, QCheckBox, QComboBox, QGraphicsOpacityEffect
)

APP_NAME = "NOVA"
CATALOG_URL = "https://fortnite-api.com/v2/cosmetics/br?language=en"


class CatalogWorker(QThread):
    loaded = Signal(list)
    failed = Signal(str)

    def run(self):
        try:
            import json
            from urllib.request import Request, urlopen

            request = Request(
                CATALOG_URL,
                headers={"User-Agent": "NOVA-Visual-Catalog/1.0"}
            )

            with urlopen(request, timeout=25) as response:
                payload = json.loads(response.read().decode("utf-8"))

            items = payload.get("data", [])
            outfits = []

            for item in items:
                item_type = (item.get("type") or {}).get("value", "")
                name = item.get("name") or ""

                if item_type.lower() != "outfit" or not name:
                    continue

                rarity = (item.get("rarity") or {}).get("value", "Unknown")
                images = item.get("images") or {}
                icon = images.get("icon") or images.get("smallIcon") or ""

                outfits.append({
                    "name": name,
                    "rarity": rarity,
                    "icon": icon
                })

            outfits.sort(key=lambda x: x["name"].casefold())
            self.loaded.emit(outfits)

        except Exception as exc:
            self.failed.emit(str(exc))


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

    def __init__(self, name, rarity, icon_url, clicked):
        super().__init__()

        self.setObjectName("panel")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.name = name
        self.icon_url = icon_url
        self.clicked = clicked
        self.icon_loaded = False

        self.setMinimumSize(145, 165)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        self.art = QLabel("NOVA")
        self.art.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.art.setMinimumHeight(105)
        self.art.setStyleSheet(
            "font-size:22px; font-weight:800; color:#bda4ff; "
            "background:#26213e; border-radius:12px; padding:8px;"
        )

        self.art.setScaledContents(False)

        title = QLabel(name)
        title.setStyleSheet("font-weight:700;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setWordWrap(True)

        tag = QLabel(str(rarity).upper())
        tag.setObjectName("muted")
        tag.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tag.setStyleSheet("font-size:9px; letter-spacing:1px;")

        layout.addWidget(self.art, 1)
        layout.addWidget(title)
        layout.addWidget(tag)

    def set_icon(self, data):
        pixmap = QPixmap()

        if pixmap.loadFromData(data):
            self.art.setText("")
            self.art.setPixmap(
                pixmap.scaled(
                    125, 105,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        self.icon_loaded = True

    def set_selected(self, selected):
        if selected:
            self.setStyleSheet(
                "QFrame#panel { border: 2px solid #a98bff; "
                "background:#201b35; border-radius:16px; }"
            )
        else:
            self.setStyleSheet("")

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

        self.catalog = []
        self.skin_cards = []
        self.icon_replies = {}

        self.network = QNetworkAccessManager(self)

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

        self.swap_button = QPushButton("Swap")
        self.swap_button.clicked.connect(self.apply_swap_preview)
        sl.addWidget(self.swap_button)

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

        self.skin_scroll.verticalScrollBar().valueChanged.connect(
            self.load_visible_icons
        )

        self.catalog_status = QLabel("Loading outfit catalog...")
        self.catalog_status.setObjectName("muted")
        layout.insertWidget(1, self.catalog_status)

        self.load_catalog()

        return page

    def load_catalog(self):
        self.catalog_status.setText(
            "Downloading the latest outfit list..."
        )

        self.catalog_worker = CatalogWorker(self)
        self.catalog_worker.loaded.connect(self.catalog_loaded)
        self.catalog_worker.failed.connect(self.catalog_failed)
        self.catalog_worker.start()

    def catalog_loaded(self, outfits):
        self.catalog = outfits

        self.catalog_status.setText(
            f"Loaded {len(outfits):,} outfits • icons load as you scroll"
        )

        self.populate_skins()

    def catalog_failed(self, error):
        self.catalog_status.setText(
            "Could not load online catalog. Check your internet and press Reload."
        )

        if hasattr(self, "reload_button"):
            self.reload_button.deleteLater()

        self.reload_button = QPushButton("Reload catalog")
        self.reload_button.clicked.connect(self.load_catalog)

        self.catalog_status.parentWidget().layout().insertWidget(
            2, self.reload_button
        )

    def populate_skins(self):

        while self.skin_grid.count():
            item = self.skin_grid.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        self.skin_cards = []

        query = self.search.text().strip().casefold()

        visible = [
            item for item in self.catalog
            if query in item["name"].casefold()
        ]

        for i, item in enumerate(visible):

            card = SkinCard(
                item["name"],
                item["rarity"],
                item["icon"],
                self.choose_skin
            )

            card.set_selected(item["name"] == self.swap_skin)

            self.skin_grid.addWidget(card, i // 4, i % 4)
            self.skin_cards.append(card)

        self.skin_grid.setRowStretch(
            (len(visible) + 3) // 4, 1
        )

        self.catalog_status.setText(
            f"Showing {len(visible):,} of {len(self.catalog):,} outfits "
            "• click a card to select"
        )

        self.load_visible_icons()

    def load_visible_icons(self, *_):

        if not self.skin_cards:
            return

        bar = self.skin_scroll.verticalScrollBar()

        row_height = 185

        first_row = max(
            0,
            bar.value() // row_height - 1
        )

        visible_rows = max(
            4,
            self.skin_scroll.viewport().height() // row_height + 3
        )

        start = first_row * 4
        end = min(
            len(self.skin_cards),
            (first_row + visible_rows) * 4
        )

        for card in self.skin_cards[start:end]:

            if card.icon_loaded or not card.icon_url:
                continue

            card.icon_loaded = True

            request = QNetworkRequest(QUrl(card.icon_url))
            reply = self.network.get(request)

            self.icon_replies[reply] = card

            reply.finished.connect(
                lambda r=reply: self.icon_finished(r)
            )

    def icon_finished(self, reply):

        card = self.icon_replies.pop(reply, None)

        if card is not None:
            if reply.error() == QNetworkReply.NetworkError.NoError:
                card.set_icon(bytes(reply.readAll()))

        reply.deleteLater()

    def choose_skin(self, name):

        if name == self.selected_skin:
            return

        self.swap_skin = name

        for card in self.skin_cards:
            card.set_selected(card.name == name)

        self.swap_label.setText(
            f"{self.selected_skin}  →  {self.swap_skin}"
        )

        self.swap_hint.setText(
            f"Preview selected: {name}"
        )

    def apply_swap_preview(self):

        if not self.swap_skin:
            return

        self.selected_skin = self.swap_skin

        self.swap_label.setText(
            f"Preview: {self.selected_skin}"
        )

        self.swap_hint.setText(
            "Swap preview updated — this is only a visual demo."
        )

        effect = QGraphicsOpacityEffect(self.swap_label)
        self.swap_label.setGraphicsEffect(effect)

        animation = QPropertyAnimation(
            effect, b"opacity", self
        )

        animation.setDuration(420)
        animation.setStartValue(0.25)
        animation.setEndValue(1.0)
        animation.start()

        self.swap_animation = animation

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
                "Done! Visual demo complete — nothing was changed in Fortnite."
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
            "NOVA is a standalone visual showcase with a live outfit catalog. "
            "Selecting, swapping and completing the 1–100% bar are simulated only. "
            "It does not connect to Fortnite, unlock cosmetics, or modify game files."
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
