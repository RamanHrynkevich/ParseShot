from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtGui import QPainter, QPen, QColor, QKeyEvent
from PyQt6.QtCore import Qt, QRect, pyqtSignal
from PIL import ImageGrab


class ScreenshotOverlay(QWidget):
    cancelled = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.start = None
        self.end = None
        self.screenshot = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")

        self.setCursor(Qt.CursorShape.CrossCursor)

        self.showFullScreen()

    def keyPressEvent(self, event: QKeyEvent):
        """Key press handling"""
        if event.key() == Qt.Key.Key_Escape:
            # Cancel screenshot with ESC
            self.screenshot = None
            self.cancelled.emit()
            self.close()
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start = event.position().toPoint()
            self.end = self.start
            self.update()

    def mouseMoveEvent(self, event):
        if self.start:
            self.end = event.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.start:
            x1, y1 = min(self.start.x(), self.end.x()), min(self.start.y(), self.end.y())
            x2, y2 = max(self.start.x(), self.end.x()), max(self.start.y(), self.end.y())

            # Check if area is large enough
            if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:
                self.screenshot = ImageGrab.grab(bbox=(x1, y1, x2, y2))
            else:
                self.screenshot = None

            self.close()

    def paintEvent(self, event):
        """Draw only red frame of selected area"""
        if self.start and self.end:
            painter = QPainter(self)

            # Draw red frame around selected area
            pen = QPen(QColor(255, 0, 0), 2)
            painter.setPen(pen)

            selection_rect = QRect(self.start, self.end).normalized()
            painter.drawRect(selection_rect)


def select_screenshot_area():
    """
    Select area for screenshot
    Returns PIL Image or None if cancelled
    """
    app = QApplication.instance()

    # Create overlay
    overlay = ScreenshotOverlay()

    # Variable to track cancellation
    cancelled = False

    def on_cancelled():
        nonlocal cancelled
        cancelled = True

    # Connect cancellation signal
    overlay.cancelled.connect(on_cancelled)

    # Wait for overlay to close
    overlay.show()

    # Create event processing loop
    while overlay.isVisible():
        app.processEvents()

    # If cancelled, return None
    if cancelled:
        return None

    return overlay.screenshot