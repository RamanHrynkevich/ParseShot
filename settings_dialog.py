import json
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLineEdit, QFormLayout,
    QGroupBox, QMessageBox, QDialogButtonBox, QComboBox, QLabel
)
from PyQt6.QtGui import QKeySequence, QAction
from PyQt6.QtCore import pyqtSignal
from pathlib import Path


class SettingsDialog(QDialog):
    settings_saved = pyqtSignal(dict)
    CONFIG_FILE = Path("config.json")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Settings")
        self.resize(450, 400)
        self.setup_ui()
        self.setup_shortcuts()
        self.load_config()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # --- API Settings ---
        api_box = QGroupBox("API Keys")
        api_box.setStyleSheet("""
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
        api_form = QFormLayout(api_box)

        self.api_input = QLineEdit()
        self.api_input.setPlaceholderText("Google Vision API Key")

        self.groq_input = QLineEdit()
        self.groq_input.setPlaceholderText("Groq API Key")

        api_form.addRow("Google Vision API:", self.api_input)
        api_form.addRow("Groq API:", self.groq_input)

        layout.addWidget(api_box)

        # --- Data Fields Settings ---
        fields_box = QGroupBox("Data Fields")
        fields_box.setStyleSheet("""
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
        fields_form = QFormLayout(fields_box)

        self.source_input = QLineEdit()
        self.source_input.setPlaceholderText("For example: LinkedIn, JustJoin.it, Pracuj.pl")

        self.fields_llm_input = QLineEdit()
        self.fields_llm_input.setPlaceholderText("Fields for LLM (for example: company, position, salary)")

        self.extra_fields_input = QLineEdit()
        self.extra_fields_input.setPlaceholderText("Additional fields in Excel (for example: comments, status)")

        fields_form.addRow("Data Source:", self.source_input)
        fields_form.addRow("LLM Fields:", self.fields_llm_input)
        fields_form.addRow("Additional Fields:", self.extra_fields_input)

        layout.addWidget(fields_box)

        # --- Hotkeys Settings ---
        shortcuts_box = QGroupBox("Hotkeys")
        shortcuts_box.setStyleSheet("""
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
        shortcuts_form = QFormLayout(shortcuts_box)

        self.shortcut_combo = QComboBox()
        self.shortcut_combo.addItems([
            "Ctrl+Shift+S",
            "Ctrl+S",
            "Alt+S",
            "F11",
            "F12"
        ])
        self.shortcut_combo.setToolTip("Select key combination for taking screenshot")

        shortcuts_form.addRow("Screenshot:", self.shortcut_combo)

        # Selection cancellation hint
        esc_label = QLabel("Press ESC to cancel area selection")
        esc_label.setStyleSheet("color: #666; font-style: italic; padding: 5px;")
        shortcuts_form.addRow("", esc_label)

        # Additional information
        info_label = QLabel("• Select area with left mouse button\n• ESC - cancel selection\n• 🕒 'parsed_timestamp' field is added automatically")
        info_label.setStyleSheet("color: #444; font-size: 11px; padding: 5px; background: #f8f8f8; border-radius: 3px;")
        shortcuts_form.addRow("", info_label)

        layout.addWidget(shortcuts_box)

        # --- Buttons ---
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.save_config)
        button_box.rejected.connect(self.reject)

        layout.addWidget(button_box)

    def setup_shortcuts(self):
        """Hotkeys for dialog"""
        # Enter for saving
        save_shortcut = QAction("Save", self)
        save_shortcut.setShortcut(QKeySequence("Return"))
        save_shortcut.triggered.connect(self.save_config)
        self.addAction(save_shortcut)

        # Escape for cancel
        cancel_shortcut = QAction("Cancel", self)
        cancel_shortcut.setShortcut(QKeySequence("Escape"))
        cancel_shortcut.triggered.connect(self.reject)
        self.addAction(cancel_shortcut)

    def save_config(self):
        """Save configuration"""
        config = {
            "vision_api": self.api_input.text().strip(),
            "groq_api": self.groq_input.text().strip(),
            "source": self.source_input.text().strip(),
            "fields_llm": self.fields_llm_input.text().strip(),
            "extra_fields": self.extra_fields_input.text().strip(),
            "screenshot_shortcut": self.shortcut_combo.currentText()
        }

        try:
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2)

            self.settings_saved.emit(config)
            QMessageBox.information(self, "✅ Success", "Settings saved successfully!")
            self.accept()

        except Exception as e:
            QMessageBox.critical(self, "❌ Error", f"Failed to save settings: {e}")

    def load_config(self):
        """Load configuration into input fields"""
        if not self.CONFIG_FILE.exists():
            return

        try:
            config = json.loads(self.CONFIG_FILE.read_text(encoding="utf-8"))
            self.api_input.setText(config.get("vision_api", ""))
            self.groq_input.setText(config.get("groq_api", ""))
            self.source_input.setText(config.get("source", ""))
            self.fields_llm_input.setText(config.get("fields_llm", ""))
            self.extra_fields_input.setText(config.get("extra_fields", ""))

            # Set hotkeys
            shortcut = config.get("screenshot_shortcut", "Ctrl+Shift+S")
            index = self.shortcut_combo.findText(shortcut)
            if index >= 0:
                self.shortcut_combo.setCurrentIndex(index)

        except Exception as e:
            print(f"⚠️ Config loading error: {e}")