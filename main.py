import sys
import os
import json
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QMenu,
    QSystemTrayIcon, QDialog, QFormLayout, QSlider, QSpinBox, 
    QDialogButtonBox, QColorDialog, QPushButton
)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QColor, QAction, QPainter

from bybit_ws import BybitWSThread

CONFIG_PATH = "config.json"
DEFAULT_CONFIG = {
    "opacity": 0.8,
    "font_size": 16,
    "font_color": "#FFFFFF",
    "bg_color": "#000000",
    "x": 100,
    "y": 100,
    "click_through": False,
    "up_color": "#00FF00",
    "down_color": "#FF0000",
}

class TickerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.old_prices = {"BTCUSDT": 0.0, "ETHUSDT": 0.0}
        self.current_prices = {"BTCUSDT": 0.0, "ETHUSDT": 0.0}
        
        self.init_ui()
        self.init_tray()
        
        # 启动后台 WebSocket 线程
        self.ws_thread = BybitWSThread()
        self.ws_thread.price_updated.connect(self.update_prices)
        self.ws_thread.start()

    def load_config(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    config = DEFAULT_CONFIG.copy()
                    config.update(data)
                    return config
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        self.config["x"] = self.x()
        self.config["y"] = self.y()
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4)
        except Exception:
            pass

    def init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(15, 10, 15, 10)
        self.layout.setSpacing(5)
        
        self.btc_label = QLabel("BTCUSDT: 连接中...")
        self.eth_label = QLabel("ETHUSDT: 连接中...")
        self.layout.addWidget(self.btc_label)
        self.layout.addWidget(self.eth_label)
        
        self.setLayout(self.layout)
        
        self.apply_config_styles()
        self.move(self.config["x"], self.config["y"])
        
        self.apply_click_through()

    def apply_config_styles(self):
        font = QFont("Arial", self.config["font_size"], QFont.Weight.Bold)
        self.btc_label.setFont(font)
        self.eth_label.setFont(font)
        self.setWindowOpacity(self.config["opacity"])

    def apply_click_through(self):
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool
        if self.config["click_through"]:
            flags |= Qt.WindowType.WindowTransparentForInput
        
        self.setWindowFlags(flags)
        self.show()

    def paintEvent(self, event):
        bg_color = QColor(self.config["bg_color"])
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(bg_color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect(), 8.0, 8.0)

    # 拖拽移动
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()

    # 右键菜单
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        
        settings_action = QAction("打开设置面板 (Settings)", self)
        settings_action.triggered.connect(self.open_settings)
        menu.addAction(settings_action)
        
        click_through_action = QAction("开启鼠标穿透 (Enable Click-Through)", self)
        click_through_action.triggered.connect(self.enable_click_through)
        menu.addAction(click_through_action)
        
        menu.addSeparator()
        
        exit_action = QAction("完全退出 (Exit)", self)
        exit_action.triggered.connect(self.quit_app)
        menu.addAction(exit_action)
        
        menu.exec(event.globalPos())

    def enable_click_through(self):
        self.config["click_through"] = True
        self.save_config()
        self.apply_click_through()
        self.tray_icon.showMessage(
            "提示", 
            "鼠标穿透已开启！您将无法点击悬浮窗。\n如需恢复，请右击这里的托盘图标解开穿透。", 
            QSystemTrayIcon.MessageIcon.Information, 
            3000
        )

    def disable_click_through(self):
        self.config["click_through"] = False
        self.save_config()
        self.apply_click_through()
        self.tray_icon.showMessage(
            "提示", 
            "鼠标穿透已解除", 
            QSystemTrayIcon.MessageIcon.Information, 
            2000
        )

    def init_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon))
        
        tray_menu = QMenu()
        
        settings_action = QAction("设置", self)
        settings_action.triggered.connect(self.open_settings)
        tray_menu.addAction(settings_action)
        
        self.toggle_ct_action = QAction("关闭鼠标穿透", self)
        self.toggle_ct_action.triggered.connect(self.disable_click_through)
        tray_menu.addAction(self.toggle_ct_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("退出程序", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def open_settings(self):
        dialog = SettingsDialog(self.config, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.config = dialog.get_config()
            self.save_config()
            self.apply_config_styles()
            self.apply_click_through()
            self.update_prices(self.prices_raw) # force refresh labels

    # 保存一下最新的原始数据以供刷新颜色
    prices_raw = {}

    def update_prices(self, prices):
        self.prices_raw = prices
        for symbol, price_str in prices.items():
            try:
                new_price = float(price_str)
                old_price = self.old_prices.get(symbol, new_price)
                self.current_prices[symbol] = new_price
                
                # 判断涨跌颜色
                color = self.config["font_color"]
                if new_price > old_price:
                    color = self.config["up_color"]
                elif new_price < old_price:
                    color = self.config["down_color"]
                
                text = f"{symbol[:3]}: {new_price}"
                
                if symbol == "BTCUSDT":
                    self.btc_label.setText(text)
                    self.btc_label.setStyleSheet(f"color: {color};")
                elif symbol == "ETHUSDT":
                    self.eth_label.setText(text)
                    self.eth_label.setStyleSheet(f"color: {color};")
                
                self.old_prices[symbol] = new_price
            except ValueError:
                pass
        
        self.adjustSize()

    def quit_app(self):
        self.save_config()
        self.ws_thread.stop()
        QApplication.quit()

    def closeEvent(self, event):
        self.quit_app()


class SettingsDialog(QDialog):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setWindowTitle("悬浮窗设置")
        # Ensure it pops up and is interactable even if main window is transparent to input
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint | Qt.WindowType.WindowStaysOnTopHint)
        self.config = config.copy()
        
        layout = QFormLayout(self)
        
        # 透明度
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(10, 100)
        self.opacity_slider.setValue(int(self.config["opacity"] * 100))
        layout.addRow("透明度 (%):", self.opacity_slider)
        
        # 字体大小
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 72)
        self.font_size_spin.setValue(self.config["font_size"])
        layout.addRow("字体大小:", self.font_size_spin)
        
        # 颜色选择按钮
        self.font_color_btn = QPushButton("修改")
        self.font_color_btn.clicked.connect(lambda: self.pick_color("font_color"))
        self.font_color_btn.setStyleSheet(f"background-color: {self.config.get('font_color', '#FFF')}; color: #000")
        layout.addRow("普通文字颜色:", self.font_color_btn)
        
        self.up_color_btn = QPushButton("修改")
        self.up_color_btn.clicked.connect(lambda: self.pick_color("up_color"))
        self.up_color_btn.setStyleSheet(f"background-color: {self.config.get('up_color', '#0F0')}; color: #000")
        layout.addRow("上涨颜色:", self.up_color_btn)

        self.down_color_btn = QPushButton("修改")
        self.down_color_btn.clicked.connect(lambda: self.pick_color("down_color"))
        self.down_color_btn.setStyleSheet(f"background-color: {self.config.get('down_color', '#F00')}; color: #000")
        layout.addRow("下跌颜色:", self.down_color_btn)
        
        self.bg_color_btn = QPushButton("修改")
        self.bg_color_btn.clicked.connect(lambda: self.pick_color("bg_color"))
        self.bg_color_btn.setStyleSheet(f"background-color: {self.config.get('bg_color', '#000')}; color: #FFF")
        layout.addRow("背景颜色:", self.bg_color_btn)

        # 底部按钮
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def pick_color(self, key):
        current_color = QColor(self.config.get(key, "#ffffff"))
        color = QColorDialog.getColor(current_color, self, "选择颜色")
        if color.isValid():
            hex_color = color.name()
            self.config[key] = hex_color
            fg_color = "#000" if color.lightness() > 128 else "#FFF"
            
            if key == "font_color":
                self.font_color_btn.setStyleSheet(f"background-color: {hex_color}; color: {fg_color}")
            elif key == "up_color":
                self.up_color_btn.setStyleSheet(f"background-color: {hex_color}; color: {fg_color}")
            elif key == "down_color":
                self.down_color_btn.setStyleSheet(f"background-color: {hex_color}; color: {fg_color}")
            elif key == "bg_color":
                self.bg_color_btn.setStyleSheet(f"background-color: {hex_color}; color: {fg_color}")

    def get_config(self):
        self.config["opacity"] = self.opacity_slider.value() / 100.0
        self.config["font_size"] = self.font_size_spin.value()
        return self.config

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    window = TickerWindow()
    window.show()
    sys.exit(app.exec())
