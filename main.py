
import sys
import json
import urllib.request

from PySide6.QtCore import Qt, QThread, Signal, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPixmap, QColor
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QLineEdit, QVBoxLayout, QHBoxLayout, QGridLayout, QScrollArea,
    QStackedWidget, QProgressBar, QSizePolicy, QGraphicsOpacityEffect
)


API_URL = "https://fortnite-api.com/v2/cosmetics/br?language=en"


STYLE = """
* {
    font-family: "Segoe UI";
}
QMainWindow, QWidget#root {
    background: #090b10;
    color: #f1f3f8;
}
QFrame#sidebar {
    background: #10141d;
    border-right: 1px solid #202735;
}
QLabel#logo {
    color: #a78bfa;
    font-size: 25px;
    font-weight: 900;
    letter-spacing: 5px;
}
QLabel#smallLogo {
    color: #68758b;
    font-size: 9px;
    letter-spacing: 3px;
}
QPushButton#nav {
    background: transparent;
    color: #929db0;
    border: 0;
    border-radius: 12px;
    padding: 15px;
    text-align: left;
    font-size: 14px;
}
QPushButton#nav:hover {
    background: #1a2230;
    color: white;
}
QPushButton#nav:checked {
    background: #222b3b;
    color: #c4a7ff;
    border-left: 3px solid #a78bfa;
}
QLabel#pageTitle {
    font-size: 25px;
    font-weight: 800;
    color: #f6f7fb;
}
QLabel#subTitle {
    color: #78869c;
    font-size: 12px;
}
QLineEdit {
    background: #121824;
    color: white;
    border: 1px solid #293447;
    border-radius: 10px;
    padding: 12px 15px;
    selection-background-color: #8055d8;
}
QLineEdit:focus {
    border: 1px solid #9b78ee;
}
QFrame#card {
    background: #121722;
    border: 1px solid #202a39;
    border-radius: 12px;
}
QFrame#card:hover {
    background: #1b2231;
    border: 1px solid #9870ed;
}
QFrame#card[selected="true"] {
    background: #211b35;
    border: 2px solid #a47af5;
}
QLabel#skinName {
    color: #f0f2f7;
    font-size: 12px;
    font-weight: 700;
}
QLabel#rarity {
    color: #8491a6;
    font-size: 9px;
    letter-spacing: 1px;
}
QFrame#details {
    background: #10151f;
    border: 1px solid #242e3e;
    border-radius: 15px;
}
QLabel#detailName {
    font-size: 23px;
    font-weight: 800;
}
QPushButton#primary {
    background: #8055d8;
    color: white;
    border: 1px solid #a888f4;
    border-radius: 9px;
    padding: 12px 18px;
    font-weight: 700;
}
QPushButton#primary:hover {
    background: #956be9;
}
QPushButton#secondary {
    background: #1c2635;
    color: #e2e8f0;
    border: 1px solid #344157;
    border-radius: 9px;
    padding: 11px 18px;
}
QPushButton#secondary:hover {
    background: #29364a;
}
QProgressBar {
    background: #202838;
    border: 0;
    border-radius: 5px;
    height: 8px;
    text-align: center;
}
QProgressBar::chunk {
    background: #9b73ee;
    border-radius: 5px;
}
QScrollArea {
    border: 0;
    background: transparent;
}
QScrollBar:vertical {
    background: #0d1119;
    width: 9px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #354158;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #8060c4;
}
"""


class CatalogWorker(QThread):
    loaded = Signal(list)
    failed = Signal(str)

    def run(self):
        try:
            request = urllib.request.Request(
                API_URL,
                headers={"User-Agent": "NOVA-Cosmetics-Viewer/1.0"}
            )
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))

            outfits = []
            for item in payload.get("data", []):
                item_type = item.get("type", {})
                if item_type.get("value") != "outfit":
                    continue

                images = item.get("images", {})
                icon_url = images.get("icon") or images.get("smallIcon")

                outfits.append({
                    "name": item.get("name", "Unknown Outfit"),
                    "rarity": item.get("rarity", {}).get("value", "Unknown"),
                    "image": icon_url or "",
                })

            outfits.sort(key=lambda item: item["name"].lower())
            self.loaded.emit(outfits)

        except Exception as error:
            self.failed.emit(str(error))


class SkinCard(QFrame):
    clicked = Signal(dict)

    def __init__(self, skin, parent=None):
        super().__init__(parent)
        self.skin = skin
        self.setObjectName("card")
        self.setProperty("selected", False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(145, 177)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 9)
        layout.setSpacing(5)

        self.image_label = QLabel("Loading")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setFixedSize(127, 119)
        self.image_label.setStyleSheet(
            "background:#1c2331;border-radius:8px;color:#6f7d92;"
        )
        self.image_label.setScaledContents(False)
        layout.addWidget(self.image_label, alignment=Qt.AlignmentFlag.AlignCenter)

        name = QLabel(skin["name"])
        name.setObjectName("skinName")
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setWordWrap(True)
        name.setMaximumHeight(29)
        layout.addWidget(name)

        rarity = QLabel(skin["rarity"].upper())
        rarity.setObjectName("rarity")
        rarity.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(rarity)

    def set_image(self, pixmap):
        if pixmap.isNull():
            self.image_label.setText("No image")
            return

        scaled = pixmap.scaled(
            127, 119,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.image_label.setPixmap(scaled)

    def set_selected(self, selected):
        self.setProperty("selected", selected)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.skin)
        super().mousePressEvent(event)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NOVA")
        self.resize(1450, 900)
        self.setMinimumSize(1050, 650)

        self.catalog = []
        self.filtered = []
        self.cards = []
        self.selected_skin = None
        self.image_cache = {}
        self.image_replies = {}
        self.batch_size = 80
        self.shown_count = 0
        self.progress_value = 0

        self.network = QNetworkAccessManager(self)
        self.worker = None

        self.build_ui()
        self.load_catalog()

    def build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # LEFT SIDEBAR
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(83)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(10, 22, 10, 18)
        side_layout.setSpacing(12)

        logo = QLabel("N")
        logo.setObjectName("logo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.addWidget(logo)

        side_layout.addSpacing(22)

        self.nav_buttons = []
        nav_items = [
            ("▦", "Locker", 0),
            ("✦", "Modifications", 1),
            ("⚙", "Settings", 2),
        ]

        for symbol, tooltip, index in nav_items:
            button = QPushButton(symbol)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.setFixedSize(58, 54)
            button.setToolTip(tooltip)
            button.clicked.connect(
                lambda checked=False, page=index: self.switch_page(page)
            )
            side_layout.addWidget(button, alignment=Qt.AlignmentFlag.AlignCenter)
            self.nav_buttons.append(button)

        self.nav_buttons[0].setChecked(True)
        side_layout.addStretch()

        status = QLabel("●")
        status.setStyleSheet("color:#55d6a0;font-size:16px;")
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.addWidget(status)

        outer.addWidget(sidebar)

        # MAIN PAGE STACK
        self.pages = QStackedWidget()
        outer.addWidget(self.pages, 1)

        self.build_locker_page()
        self.build_modifications_page()
        self.build_settings_page()

    def build_locker_page(self):
        page = QWidget()
        main = QVBoxLayout(page)
        main.setContentsMargins(25, 22, 25, 20)
        main.setSpacing(16)

        # HEADER
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title = QLabel("OUTFIT LOCKER")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Browse your cosmetic collection")
        subtitle.setObjectName("subTitle")
        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        header.addLayout(title_area)
        header.addStretch()

        self.search = QLineEdit()
        self.search.setPlaceholderText("⌕   Search outfits...")
        self.search.setFixedWidth(270)
        self.search.textChanged.connect(self.search_outfits)
        header.addWidget(self.search)

        main.addLayout(header)

        self.catalog_status = QLabel("Connecting to cosmetic catalog...")
        self.catalog_status.setObjectName("subTitle")
        main.addWidget(self.catalog_status)

        # CONTENT: GRID + DETAILS PANEL
        content = QHBoxLayout()
        content.setSpacing(17)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.grid_host = QWidget()
        self.grid_layout = QGridLayout(self.grid_host)
        self.grid_layout.setContentsMargins(3, 3, 8, 3)
        self.grid_layout.setSpacing(12)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.grid_host)
        self.scroll.verticalScrollBar().valueChanged.connect(self.check_load_more)
        content.addWidget(self.scroll, 1)

        # RIGHT DETAILS PANEL
        details = QFrame()
        details.setObjectName("details")
        details.setFixedWidth(260)

        detail_layout = QVBoxLayout(details)
        detail_layout.setContentsMargins(16, 18, 16, 18)
        detail_layout.setSpacing(12)

        section = QLabel("SELECTED OUTFIT")
        section.setStyleSheet(
            "color:#9b85c7;font-size:10px;letter-spacing:2px;"
        )
        detail_layout.addWidget(section)

        self.preview_image = QLabel("NOVA")
        self.preview_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_image.setFixedHeight(220)
        self.preview_image.setStyleSheet(
            "background:#171e2b;border:1px solid #293448;"
            "border-radius:12px;color:#9b85c7;font-size:30px;"
            "font-weight:900;"
        )
        detail_layout.addWidget(self.preview_image)

        self.detail_name = QLabel("Choose an outfit")
        self.detail_name.setObjectName("detailName")
        self.detail_name.setWordWrap(True)
        detail_layout.addWidget(self.detail_name)

        self.detail_rarity = QLabel("SELECT A CARD TO PREVIEW")
        self.detail_rarity.setObjectName("subTitle")
        detail_layout.addWidget(self.detail_rarity)

        detail_layout.addSpacing(8)

        self.swap_button = QPushButton("⇄   Swap Preview")
        self.swap_button.setObjectName("secondary")
        self.swap_button.clicked.connect(self.swap_preview)
        detail_layout.addWidget(self.swap_button)

        self.done_button = QPushButton("Done  →")
        self.done_button.setObjectName("primary")
        self.done_button.clicked.connect(self.start_fake_progress)
        detail_layout.addWidget(self.done_button)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.hide()
        detail_layout.addWidget(self.progress)

        self.progress_text = QLabel(
            "Visual preview only. No game changes."
        )
        self.progress_text.setObjectName("subTitle")
        self.progress_text.setWordWrap(True)
        detail_layout.addWidget(self.progress_text)

        detail_layout.addStretch()

        content.addWidget(details)
        main.addLayout(content, 1)

        self.pages.addWidget(page)

    def build_modifications_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(18)

        title = QLabel("MODIFICATIONS")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        subtitle = QLabel(
            "Visual demo controls — these do not affect Fortnite."
        )
        subtitle.setObjectName("subTitle")
        layout.addWidget(subtitle)

        options = [
            ("✦", "Interface effects", "Decorative interface preview"),
            ("◈", "Card animations", "Preview selection animations"),
            ("▣", "Locker layout", "Visual gallery layout demo"),
            ("◉", "Preview lighting", "Decorative preview appearance"),
        ]

        for symbol, name, description in options:
            tile = QFrame()
            tile.setObjectName("details")
            row = QHBoxLayout(tile)
            row.setContentsMargins(18, 15, 18, 15)

            icon = QLabel(symbol)
            icon.setStyleSheet("font-size:22px;color:#a78bfa;")
            row.addWidget(icon)

            words = QVBoxLayout()
            heading = QLabel(name)
            heading.setStyleSheet("font-size:14px;font-weight:700;")
            desc = QLabel(description)
            desc.setObjectName("subTitle")
            words.addWidget(heading)
            words.addWidget(desc)
            row.addLayout(words)
            row.addStretch()

            demo = QPushButton("Preview")
            demo.setObjectName("secondary")
            demo.clicked.connect(
                lambda checked=False, text=name:
                self.progress_text.setText(text + " — visual demo only.")
            )
            row.addWidget(demo)

            layout.addWidget(tile)

        layout.addStretch()
        self.pages.addWidget(page)

    def build_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(16)

        title = QLabel("SETTINGS")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        subtitle = QLabel("Customize the NOVA window.")
        subtitle.setObjectName("subTitle")
        layout.addWidget(subtitle)

        always_top = QPushButton("Toggle always on top")
        always_top.setObjectName("secondary")
        always_top.clicked.connect(self.toggle_always_on_top)
        layout.addWidget(always_top)

        smaller = QPushButton("Smaller window")
        smaller.setObjectName("secondary")
        smaller.clicked.connect(lambda: self.resize(1150, 760))
        layout.addWidget(smaller)

        larger = QPushButton("Larger window")
        larger.setObjectName("secondary")
        larger.clicked.connect(lambda: self.resize(1500, 950))
        layout.addWidget(larger)

        info = QLabel(
            "NOVA is a standalone cosmetic gallery and visual simulator.\n"
            "It does not connect to Fortnite or modify game files."
        )
        info.setObjectName("subTitle")
        info.setWordWrap(True)
        layout.addWidget(info)

        layout.addStretch()
        self.pages.addWidget(page)

    def switch_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

    def load_catalog(self):
        self.catalog_status.setText("Downloading the latest outfit list...")
        self.worker = CatalogWorker(self)
        self.worker.loaded.connect(self.catalog_loaded)
        self.worker.failed.connect(self.catalog_failed)
        self.worker.start()

    def catalog_loaded(self, outfits):
        self.catalog = outfits
        self.filtered = outfits
        self.catalog_status.setText(
            f"{len(outfits):,} outfits available  •  Select an outfit to preview"
        )
        self.reset_grid()

    def catalog_failed(self, error):
        self.catalog_status.setText(
            "Could not load the outfit catalog. Check your internet connection."
        )

        retry = QPushButton("Retry catalog")
        retry.setObjectName("primary")
        retry.clicked.connect(self.retry_catalog)
        self.grid_layout.addWidget(retry, 0, 0)

    def retry_catalog(self):
        self.clear_grid()
        self.load_catalog()

    def search_outfits(self, text):
        query = text.strip().lower()

        if not query:
            self.filtered = self.catalog
        else:
            self.filtered = [
                skin for skin in self.catalog
                if query in skin["name"].lower()
                or query in skin["rarity"].lower()
            ]

        self.reset_grid()
        self.catalog_status.setText(
            f"Showing {len(self.filtered):,} matching outfits"
        )

    def clear_grid(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        self.cards = []
        self.shown_count = 0

    def reset_grid(self):
        self.clear_grid()
        self.add_next_batch()

    def add_next_batch(self):
        start = self.shown_count
        end = min(start + self.batch_size, len(self.filtered))

        for index in range(start, end):
            skin = self.filtered[index]
            card = SkinCard(skin)
            card.clicked.connect(self.select_skin)

            row = (index - start + start) // 5
            column = index % 5

            self.grid_layout.addWidget(card, row, column)
            self.cards.append(card)

            if skin["image"]:
                self.load_card_image(skin["image"], card)

        self.shown_count = end

        if self.shown_count < len(self.filtered):
            self.catalog_status.setText(
                f"Showing {self.shown_count:,} of "
                f"{len(self.filtered):,} outfits  •  Scroll for more"
            )
        else:
            self.catalog_status.setText(
                f"Showing all {len(self.filtered):,} matching outfits"
            )

    def check_load_more(self, value):
        bar = self.scroll.verticalScrollBar()
        if value >= bar.maximum() - 180:
            if self.shown_count < len(self.filtered):
                self.add_next_batch()

    def load_card_image(self, url, card):
        if url in self.image_cache:
            card.set_image(self.image_cache[url])
            return

        request = QNetworkRequest(url)
        request.setTransferTimeout(15000)
        reply = self.network.get(request)
        self.image_replies[reply] = (url, card)
        reply.finished.connect(
            lambda r=reply: self.finish_card_image(r)
        )

    def finish_card_image(self, reply):
        info = self.image_replies.pop(reply, None)

        if info:
            url, card = info
            pixmap = QPixmap()
            pixmap.loadFromData(bytes(reply.readAll()))

            if not pixmap.isNull():
                self.image_cache[url] = pixmap
                card.set_image(pixmap)

        reply.deleteLater()

    def select_skin(self, skin):
        self.selected_skin = skin
        self.detail_name.setText(skin["name"])
        self.detail_rarity.setText(skin["rarity"].upper())

        for card in self.cards:
            card.set_selected(card.skin is skin)

        self.preview_image.setText("Loading preview...")
        self.preview_image.setPixmap(QPixmap())

        url = skin.get("image", "")
        if url:
            if url in self.image_cache:
                self.show_detail_image(self.image_cache[url])
            else:
                request = QNetworkRequest(url)
                request.setTransferTimeout(15000)
                reply = self.network.get(request)
                reply.finished.connect(
                    lambda r=reply: self.finish_detail_image(r)
                )

    def finish_detail_image(self, reply):
        pixmap = QPixmap()
        pixmap.loadFromData(bytes(reply.readAll()))

        if not pixmap.isNull():
            self.show_detail_image(pixmap)

        reply.deleteLater()

    def show_detail_image(self, pixmap):
        scaled = pixmap.scaled(
            220, 210,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.preview_image.setPixmap(scaled)
        self.preview_image.setText("")

        effect = QGraphicsOpacityEffect(self.preview_image)
        self.preview_image.setGraphicsEffect(effect)

        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(260)
        animation.setStartValue(0.25)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.start()
        self.preview_animation = animation

    def swap_preview(self):
        if not self.selected_skin:
            self.progress_text.setText("Choose an outfit first.")
            return

        self.progress_text.setText(
            "Preview swapped to " + self.selected_skin["name"] + "."
        )

    def start_fake_progress(self):
        if not self.selected_skin:
            self.progress_text.setText("Choose an outfit first.")
            return

        self.progress_value = 0
        self.progress.setValue(0)
        self.progress.show()
        self.done_button.setEnabled(False)
        self.progress_text.setText("Running visual preview...")

        self.progress_timer = QTimer(self)
        self.progress_timer.timeout.connect(self.update_fake_progress)
        self.progress_timer.start(25)

    def update_fake_progress(self):
        self.progress_value = min(100, self.progress_value + 2)
        self.progress.setValue(self.progress_value)

        if self.progress_value >= 100:
            self.progress_timer.stop()
            self.done_button.setEnabled(True)
            self.progress_text.setText(
                "Preview complete! Nothing was changed in Fortnite."
            )

    def toggle_always_on_top(self):
        enabled = not bool(self.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        self.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
