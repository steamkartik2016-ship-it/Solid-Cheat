import sys, json, math, urllib.request
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QVariantAnimation, QPropertyAnimation, QEasingCurve, QRectF, QRect, QPointF
from PySide6.QtGui import QPixmap, QColor, QPainter, QLinearGradient, QRadialGradient, QPen, QPainterPath, QFont
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PySide6.QtWidgets import *

API_URL = "https://fortnite-api.com/v2/cosmetics/br?language=en"
RARITY = {"common":"#9aa3b2","uncommon":"#4ade80","rare":"#38bdf8","epic":"#c084fc","legendary":"#fb923c","mythic":"#facc15"}
STYLE = """
* { font-family:'Segoe UI'; color:#f4f2ff; }
QMainWindow { background:#000; }
QScrollArea, QScrollArea > QWidget > QWidget, QStackedWidget, QWidget#page { background:transparent; border:0; }
QFrame#panel { background:rgba(14,12,24,225); border:1px solid #2a2145; border-radius:18px; }
QLabel#title { font-size:28px; font-weight:900; letter-spacing:3px; }
QLabel#sub { color:#8d86a8; font-size:12px; }
QLineEdit { background:#0d0b17; border:1px solid #2a2145; border-radius:12px; padding:12px 15px; }
QLineEdit:focus { border:1px solid #a855f7; }
QPushButton { background:#151126; border:1px solid #30264f; border-radius:12px; padding:12px; font-weight:700; }
QPushButton:hover { background:#221a3d; border-color:#a855f7; }
QPushButton:pressed { background:#0f0c1c; }
QPushButton#primary { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #7c3aed,stop:1 #2563eb); border:0; }
QPushButton#primary:hover { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #9333ea,stop:1 #06b6d4); }
QPushButton#nav { background:transparent; border:0; font-size:20px; color:#77708f; }
QPushButton#nav:hover { background:#17122a; color:white; }
QPushButton#nav:checked { background:#211840; color:#d8b4fe; border-left:3px solid #a855f7; }
QProgressBar { background:#151126; border:0; border-radius:4px; max-height:8px; }
QProgressBar::chunk { border-radius:4px; background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #a855f7,stop:1 #22d3ee); }
QScrollBar:vertical { background:transparent; width:8px; }
QScrollBar::handle:vertical { background:#3b2d66; border-radius:4px; min-height:40px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical, QScrollBar::add-page, QScrollBar::sub-page { height:0; background:none; }
"""

class Galaxy(QWidget):
    """Static nebula cached once; only tiny star areas repaint, so it stays light."""
    def __init__(self):
        super().__init__(); self.t = 0.0; self.bg = QPixmap()
        self.stars = [((i*0.6180339)%1, (i*0.7548776)%1, i*1.7) for i in range(1,61)]
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(50)
    def spot(self, s): return QPointF(s[0]*self.width(), s[1]*self.height())
    def tick(self):
        if self.window().isMinimized(): return
        self.t += 0.12
        for s in self.stars[::2]:
            p = self.spot(s); self.update(int(p.x())-3, int(p.y())-3, 7, 7)
    def resizeEvent(self, e):
        self.bg = QPixmap(self.size()); self.bg.fill(QColor("#030207"))
        p = QPainter(self.bg); w, h = self.width(), self.height()
        for x, y, r, c in ((.8,.05,.55,"#4c1d95"), (.2,.95,.5,"#1e3a8a"), (.55,.5,.35,"#3b0764")):
            g = QRadialGradient(w*x, h*y, w*r); a = QColor(c); a.setAlpha(110)
            g.setColorAt(0, a); g.setColorAt(1, QColor(0,0,0,0)); p.fillRect(self.rect(), g)
        p.end()
    def paintEvent(self, e):
        p = QPainter(self); p.drawPixmap(0, 0, self.bg); p.setPen(Qt.PenStyle.NoPen)
        for s in self.stars:
            p.setBrush(QColor(220,210,255, int(110+90*math.sin(self.t+s[2])))); p.drawEllipse(self.spot(s), 1.3, 1.3)

class CatalogWorker(QThread):
    loaded = Signal(list); failed = Signal(str)
    def run(self):
        try:
            req = urllib.request.Request(API_URL, headers={"User-Agent":"NOVA-Cosmetics-Viewer/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r: data = json.loads(r.read().decode("utf-8"))
            out = []
            for x in data.get("data", []):
                if x.get("type", {}).get("value") != "outfit": continue
                im = x.get("images", {})
                out.append({"name":x.get("name","Unknown Outfit"), "rarity":x.get("rarity",{}).get("value","Unknown"),
                            "image":im.get("icon") or im.get("smallIcon") or ""})
            out.sort(key=lambda s: s["name"].lower()); self.loaded.emit(out)
        except Exception as e: self.failed.emit(str(e))

class SkinCard(QWidget):
    clicked = Signal(dict)
    def __init__(self, skin):
        super().__init__(); self.skin = skin; self.pix = None; self.hover = 0.0; self.fade = 0.0; self.selected = False
        self.setFixedSize(150, 190); self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ha = self.anim(160, "hover"); self.fa = self.anim(300, "fade")
    def anim(self, ms, attr):
        a = QVariantAnimation(self); a.setDuration(ms); a.setEasingCurve(QEasingCurve.Type.OutCubic)
        a.valueChanged.connect(lambda v: (setattr(self, attr, v), self.update())); return a
    def go(self, a, start, end): a.stop(); a.setStartValue(start); a.setEndValue(end); a.start()
    def enterEvent(self, e): self.go(self.ha, self.hover, 1.0)
    def leaveEvent(self, e): self.go(self.ha, self.hover, 0.0)
    def set_image(self, pix):
        self.pix = pix.scaled(132, 132, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.go(self.fa, 0.0, 1.0)
    def set_selected(self, v): self.selected = v; self.update()
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton: self.clicked.emit(self.skin)
    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(RARITY.get(self.skin["rarity"].lower(), "#a855f7")); lift = 4*(1-self.hover)
        r = QRectF(3, 2+lift, 144, 180)
        g = QLinearGradient(r.topLeft(), r.bottomLeft()); g.setColorAt(0, QColor("#0e0c18"))
        low = QColor(c); low.setAlpha(int(55+70*self.hover)); g.setColorAt(1, low)
        p.setBrush(QColor("#0e0c18")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(r, 14, 14)
        edge = QColor(c); edge.setAlpha(255 if self.selected else int(60+170*self.hover))
        p.setBrush(g); p.setPen(QPen(edge, 2.5 if self.selected else 1.2)); p.drawRoundedRect(r, 14, 14)
        if self.pix:
            p.setOpacity(self.fade); p.drawPixmap(int(75-self.pix.width()/2), int(8+lift), self.pix); p.setOpacity(1)
        f = QFont("Segoe UI"); f.setPixelSize(12); f.setBold(True); p.setFont(f); p.setPen(QColor("white"))
        name = p.fontMetrics().elidedText(self.skin["name"], Qt.TextElideMode.ElideRight, 132)
        p.drawText(QRect(9, int(144+lift), 132, 18), Qt.AlignmentFlag.AlignCenter, name)
        f.setPixelSize(9); p.setFont(f); p.setPen(c)
        p.drawText(QRect(9, int(163+lift), 132, 14), Qt.AlignmentFlag.AlignCenter, self.skin["rarity"].upper())

class SmoothScroll(QScrollArea):
    def __init__(self):
        super().__init__(); self.target = 0
        self.a = QPropertyAnimation(self.verticalScrollBar(), b"value", self); self.a.setDuration(260)
        self.a.setEasingCurve(QEasingCurve.Type.OutCubic)
    def wheelEvent(self, e):
        bar = self.verticalScrollBar()
        if self.a.state() != QPropertyAnimation.State.Running: self.target = bar.value()
        self.target = max(0, min(bar.maximum(), self.target - e.angleDelta().y()))
        self.a.stop(); self.a.setStartValue(bar.value()); self.a.setEndValue(self.target); self.a.start()

def label(text, name=""):
    l = QLabel(text); l.setObjectName(name); l.setWordWrap(True); return l
def button(text, fn, name=""):
    b = QPushButton(text); b.setObjectName(name); b.clicked.connect(lambda _=False: fn())
    b.setCursor(Qt.CursorShape.PointingHandCursor); return b

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("NOVA"); self.resize(1450, 900); self.setMinimumSize(1050, 650)
        self.catalog = []; self.filtered = []; self.cards = []; self.selected = None
        self.cache = {}; self.pending = {}; self.shown = 0; self.value = 0; self.cols = 0
        self.net = QNetworkAccessManager(self); self.build_ui(); self.load_catalog()
    def build_ui(self):
        root = Galaxy(); self.setCentralWidget(root); row = QHBoxLayout(root); row.setContentsMargins(0,0,18,0)
        side = QFrame(); side.setFixedWidth(84); side.setStyleSheet("background:rgba(8,6,15,235);")
        sv = QVBoxLayout(side); sv.addSpacing(16); logo = label("N"); logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet("font-size:32px;font-weight:900;color:#c084fc;background:transparent;"); sv.addWidget(logo); sv.addSpacing(24)
        self.navs = []
        for i, (icon, tip) in enumerate((("▦","Locker"), ("✦","Modifications"), ("⚙","Settings"))):
            b = button(icon, lambda i=i: self.switch_page(i), "nav"); b.setCheckable(True); b.setToolTip(tip)
            b.setFixedSize(62, 56); sv.addWidget(b); self.navs.append(b)
        sv.addStretch(); row.addWidget(side)
        self.pages = QStackedWidget(); row.addWidget(self.pages)
        self.build_locker(); self.build_mods(); self.build_settings(); self.navs[0].setChecked(True)
    def page(self, title, sub):
        w = QWidget(); w.setObjectName("page"); v = QVBoxLayout(w); v.setContentsMargins(22,22,10,18); v.setSpacing(14)
        v.addWidget(label(title,"title")); v.addWidget(label(sub,"sub")); self.pages.addWidget(w); return v
    def build_locker(self):
        v = self.page("OUTFIT LOCKER", "Browse your cosmetic collection")
        self.search = QLineEdit(); self.search.setPlaceholderText("⌕   Search outfits..."); self.search.setMaximumWidth(360)
        v.addWidget(self.search); self.status = label("", "sub"); v.addWidget(self.status)
        self.delay = QTimer(self); self.delay.setSingleShot(True); self.delay.timeout.connect(self.run_search)
        self.search.textChanged.connect(lambda _: self.delay.start(220))
        body = QHBoxLayout(); v.addLayout(body, 1)
        self.scroll = SmoothScroll(); self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        host = QWidget(); self.grid = QGridLayout(host); self.grid.setSpacing(10)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.scroll.setWidget(host); body.addWidget(self.scroll, 1)
        self.scroll.verticalScrollBar().valueChanged.connect(self.check_more)
        d = QFrame(); d.setObjectName("panel"); d.setFixedWidth(270); dv = QVBoxLayout(d); dv.setContentsMargins(18,18,18,18); dv.setSpacing(12)
        self.preview = label("NOVA"); self.preview.setFixedHeight(230); self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name = label("Choose an outfit"); self.name.setStyleSheet("font-size:20px;font-weight:900;")
        self.rarity = label("SELECT A CARD TO PREVIEW", "sub")
        for w in (label("SELECTED OUTFIT","sub"), self.preview, self.name, self.rarity): dv.addWidget(w)
        dv.addStretch(); dv.addWidget(button("⇄   Swap Preview", self.swap_preview))
        self.done = button("Done  →", self.start_progress, "primary"); dv.addWidget(self.done)
        self.bar = QProgressBar(); self.bar.setTextVisible(False); self.bar.hide(); dv.addWidget(self.bar)
        self.note = label("Visual preview only. No game changes.", "sub"); dv.addWidget(self.note); body.addWidget(d)
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick_progress)
    def build_mods(self):
        v = self.page("MODIFICATIONS", "Visual demo controls — these do not affect Fortnite.")
        for n in ("Interface effects", "Card animations", "Locker layout", "Preview lighting"):
            f = QFrame(); f.setObjectName("panel"); h = QHBoxLayout(f); h.addWidget(label("✦  " + n)); h.addStretch()
            h.addWidget(button("Preview", lambda n=n: self.toast.setText(n + " — visual demo only."))); v.addWidget(f)
        self.toast = label("", "sub"); v.addWidget(self.toast); v.addStretch()
    def build_settings(self):
        v = self.page("SETTINGS", "Customize the NOVA window.")
        for t, fn in (("Toggle always on top", self.toggle_top), ("Smaller window", lambda: self.resize(1150,760)),
                      ("Larger window", lambda: self.resize(1500,950))): v.addWidget(button(t, fn))
        v.addWidget(label("NOVA is a standalone cosmetic gallery and visual simulator.\nIt does not connect to Fortnite or modify game files.", "sub")); v.addStretch()
    def switch_page(self, i):
        for n, b in enumerate(self.navs): b.setChecked(n == i)
        if i == self.pages.currentIndex(): return
        self.pages.setCurrentIndex(i); w = self.pages.currentWidget()
        fx = QGraphicsOpacityEffect(w); w.setGraphicsEffect(fx)
        a = QPropertyAnimation(fx, b"opacity", fx); a.setDuration(240); a.setStartValue(0.0); a.setEndValue(1.0)
        a.finished.connect(lambda: w.setGraphicsEffect(None)); a.start()
    def load_catalog(self):
        self.status.setText("Downloading the latest outfit list...")
        self.worker = CatalogWorker(); self.worker.loaded.connect(self.loaded); self.worker.failed.connect(self.failed); self.worker.start()
    def loaded(self, items): self.catalog = items; self.run_search()
    def failed(self, _):
        self.status.setText("Could not load the outfit catalog. Check your internet connection.")
        self.clear(); self.grid.addWidget(button("Retry catalog", lambda: (self.clear(), self.load_catalog()), "primary"), 0, 0)
    def run_search(self):
        q = self.search.text().strip().lower()
        self.filtered = [s for s in self.catalog if q in s["name"].lower() or q in s["rarity"].lower()]
        self.clear(); self.scroll.verticalScrollBar().setValue(0); self.add_batch()
    def clear(self):
        while self.grid.count():
            w = self.grid.takeAt(0).widget(); w.hide(); w.deleteLater()
        self.cards = []; self.shown = 0
    def columns(self): return max(1, (self.scroll.viewport().width()-10)//160)
    def add_batch(self):
        self.cols = self.columns()
        for i in range(self.shown, min(self.shown+40, len(self.filtered))):
            s = self.filtered[i]; c = SkinCard(s); c.clicked.connect(self.select); c.set_selected(s is self.selected)
            self.grid.addWidget(c, i//self.cols, i%self.cols); self.cards.append(c); self.fetch(s["image"], c.set_image, c)
        self.shown = len(self.cards); self.status.setText(f"Showing {self.shown:,} of {len(self.filtered):,} outfits")
    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.cards and self.columns() != self.cols:
            self.cols = self.columns()
            for c in self.cards: self.grid.removeWidget(c)
            for i, c in enumerate(self.cards): self.grid.addWidget(c, i//self.cols, i%self.cols)
    def check_more(self, value):
        if value >= self.scroll.verticalScrollBar().maximum()-300 and self.shown < len(self.filtered): self.add_batch()
    def fetch(self, url, done, owner):
        if not url: return
        if url in self.cache: done(self.cache[url]); return
        req = QNetworkRequest(url); req.setTransferTimeout(15000); reply = self.net.get(req)
        alive = [True]; owner.destroyed.connect(lambda *_: alive.__setitem__(0, False))
        def finish():
            pix = QPixmap()
            if pix.loadFromData(bytes(reply.readAll())):
                self.cache[url] = pix
                if alive[0]: done(pix)
            reply.deleteLater()
        reply.finished.connect(finish)
    def select(self, s):
        self.selected = s; self.name.setText(s["name"]); self.rarity.setText(s["rarity"].upper())
        for c in self.cards: c.set_selected(c.skin is s)
        self.preview.setText("Loading preview...")
        def show(pix):
            if self.selected is not s: return
            a = QVariantAnimation(self); a.setDuration(320); a.setStartValue(170); a.setEndValue(230)
            a.setEasingCurve(QEasingCurve.Type.OutBack)
            a.valueChanged.connect(lambda v: self.preview.setPixmap(pix.scaled(v, v, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)))
            a.start(QVariantAnimation.DeletionPolicy.DeleteWhenStopped)
        self.fetch(s["image"], show, self.preview)
    def swap_preview(self):
        self.note.setText("Choose an outfit first." if not self.selected else f"Preview swapped to {self.selected['name']}.")
    def start_progress(self):
        if not self.selected: self.note.setText("Choose an outfit first."); return
        self.value = 0; self.bar.setValue(0); self.bar.show(); self.done.setEnabled(False)
        self.note.setText("Running visual preview..."); self.timer.start(16)
    def tick_progress(self):
        self.value = min(100, self.value+1); self.bar.setValue(self.value)
        if self.value == 100:
            self.timer.stop(); self.done.setEnabled(True); self.note.setText("Preview complete! Nothing was changed in Fortnite.")
    def toggle_top(self):
        f = Qt.WindowType.WindowStaysOnTopHint; self.setWindowFlag(f, not bool(self.windowFlags() & f)); self.show()

if __name__ == "__main__":
    app = QApplication(sys.argv); app.setStyle("Fusion"); app.setStyleSheet(STYLE)
    window = MainWindow(); window.show(); sys.exit(app.exec())
