import json
from datetime import datetime
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QPushButton, QLabel, QTextEdit,
    QMessageBox, QGroupBox, QScrollArea, QMenuBar, QMenu, QDialog
)
from PyQt6.QtGui import QPixmap, QAction, QKeySequence
from PyQt6.QtCore import Qt
from PIL import ImageQt
from screenshot import select_screenshot_area
from ocr_service import OCRService
from llm_service import LLMService
from excel_storage import ExcelStorage
from pathlib import Path


class MainWindow(QMainWindow):
    CONFIG_FILE = Path("config.json")

    def __init__(self):
        super().__init__()
        self.setWindowTitle("📸 Screenshot Parser (LLM Edition)")
        self.resize(500, 500)

        self.ocr = OCRService()
        self.llm = LLMService()
        self.excel = ExcelStorage()
        self.current_shortcut = "Ctrl+Shift+S"  # Default

        self.setup_ui()
        self.load_config()
        self.setup_shortcuts()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # --- Menu Bar ---
        menubar = QMenuBar(self)
        self.setMenuBar(menubar)

        # Menu Settings
        settings_menu = QMenu("&Settings", self)
        menubar.addMenu(settings_menu)

        # Action to open settings
        settings_action = QAction("&Open Settings", self)
        settings_action.setShortcut(QKeySequence("Ctrl+,"))
        settings_action.triggered.connect(self.open_settings)
        settings_menu.addAction(settings_action)

        # --- Take Screenshot Button ---
        self.screenshot_btn = QPushButton("🎯 Take Screenshot")
        self.screenshot_btn.setStyleSheet("font-weight: bold; font-size: 16px; padding: 10px;")
        self.screenshot_btn.clicked.connect(self.take_screenshot)
        layout.addWidget(self.screenshot_btn)

        # --- Screenshot Preview ---
        preview_box = QGroupBox()
        preview_box.setTitle("📷 Screenshot Preview")
        preview_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        preview_box.setStyleSheet("""
                QGroupBox {
                    font-weight: bold;
                    border: 1px solid #dcdcdc;
                    border-radius: 6px;
                    margin-top: 8px;
                    padding-top: 16px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    subcontrol-position: top center;
                    padding: 0 10px;
                }
            """)
        preview_layout = QVBoxLayout(preview_box)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.scroll_area.setStyleSheet("""
                QScrollArea { background: transparent; border: none; }
                QWidget { background: transparent; }
            """)

        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("background: transparent; border: none;")
        self.preview_label.setText("Screenshot will appear here")
        self.scroll_area.setWidget(self.preview_label)

        preview_layout.addWidget(self.scroll_area)
        preview_box.setMinimumHeight(250)
        layout.addWidget(preview_box, stretch=2)

        # --- Processing Results ---
        result_box = QGroupBox()
        result_box.setTitle("📋 Processing Results")
        result_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        result_box.setStyleSheet("""
                QGroupBox {
                    font-weight: bold;
                    border: 1px solid #dcdcdc;
                    border-radius: 6px;
                    margin-top: 8px;
                    padding-top: 16px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    subcontrol-position: top center;
                    padding: 0 10px;
                }
            """)
        result_layout = QVBoxLayout(result_box)

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setStyleSheet("background: #fdfdfd; border: 1px solid #e0e0e0;")
        self.result_text.setText("Processing results will appear here...")
        result_layout.addWidget(self.result_text)
        layout.addWidget(result_box, stretch=1)

    def setup_shortcuts(self):
        """Setup hotkeys based on config"""
        # Remove old hotkeys
        for action in self.actions():
            if action.text() in ["Take Screenshot", "Take Screenshot Alt"]:
                self.removeAction(action)

        # Add new hotkeys from config
        screenshot_shortcut = QAction("Take Screenshot", self)
        screenshot_shortcut.setShortcut(QKeySequence(self.current_shortcut))
        screenshot_shortcut.triggered.connect(self.take_screenshot)
        self.addAction(screenshot_shortcut)

        # Update button tooltip
        self.update_button_tooltip()

    def update_button_tooltip(self):
        """Update button tooltip with current key combination"""
        tooltip = f"Take screenshot ({self.current_shortcut})"
        self.screenshot_btn.setToolTip(tooltip)

    def open_settings(self):
        """Open settings dialog window"""
        from settings_dialog import SettingsDialog
        dialog = SettingsDialog(self)
        dialog.settings_saved.connect(self.on_settings_saved)
        dialog.exec()

    def on_settings_saved(self, config):
        """Settings save handler"""
        self.ocr.api_key = config["vision_api"]
        self.llm.api_key = config["groq_api"]

        # Update hotkeys if changed
        new_shortcut = config.get("screenshot_shortcut", "Ctrl+Shift+S")
        if new_shortcut != self.current_shortcut:
            self.current_shortcut = new_shortcut
            self.setup_shortcuts()

        QMessageBox.information(self, "✅ Success", "Settings applied!")

    def load_config(self):
        """Load configuration on startup"""
        if not self.CONFIG_FILE.exists():
            return
        try:
            config = json.loads(self.CONFIG_FILE.read_text(encoding="utf-8"))
            self.ocr.api_key = config.get("vision_api")
            self.llm.api_key = config.get("groq_api")
            self.current_shortcut = config.get("screenshot_shortcut", "Ctrl+Shift+S")
        except Exception as e:
            print(f"⚠️ Config loading error: {e}")

    def take_screenshot(self):
        """Main screenshot function"""
        # Load current settings before processing
        if self.CONFIG_FILE.exists():
            try:
                config = json.loads(self.CONFIG_FILE.read_text(encoding="utf-8"))
                source = config.get("source", "").strip() or "generic"
                fields_llm = [f.strip() for f in config.get("fields_llm", "").split(",") if f.strip()]
                extra_fields = [f.strip() for f in config.get("extra_fields", "").split(",") if f.strip()]
            except Exception as e:
                print(f"⚠️ Config loading error: {e}")
                source = "generic"
                fields_llm = []
                extra_fields = []
        else:
            source = "generic"
            fields_llm = []
            extra_fields = []

        image = select_screenshot_area()

        # If screenshot is cancelled (None) or not taken
        if image is None:
            # Don't show error message, just exit
            return

        if not image:
            self.result_text.setText("❌ Failed to take screenshot.")
            return

        # Preview
        qimage = ImageQt.ImageQt(image)
        pixmap = QPixmap.fromImage(qimage).scaledToWidth(350, Qt.TransformationMode.SmoothTransformation)
        self.preview_label.setPixmap(pixmap)

        # OCR
        result = self.ocr.process_image(image)
        text = result.get("full_text", "")
        if not text:
            self.result_text.setText("❌ Text not recognized.")
            return

        structured = self.llm.extract_data(
            text=text,
            source=source,
            fields=fields_llm
        )

        # Add automatic timestamp field
        structured["parsed_timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Add empty extra fields
        for f in extra_fields:
            if f not in structured:
                structured[f] = ""

        self.excel.save(structured)

        self.result_text.setText(
            f"📋 Recognized text:\n{text}\n\n"
            f"🌐 Source: {source}\n"
            f"🧠 LLM fields: {fields_llm}\n"
            f"➕ Extra fields: {extra_fields}\n"
            f"🕒 Processing time: {structured['parsed_timestamp']}\n\n"
            f"✅ Result:\n{structured}"
        )

    # Old method for compatibility
    def on_screenshot_clicked(self):
        """For backward compatibility with button"""
        self.take_screenshot()