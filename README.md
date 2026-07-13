# Price Monitor

一个基于 PyQt6 的桌面悬浮窗，实时显示 Bybit 交易所 BTC/USDT 和 ETH/USDT 的最新价格。

![Python](https://img.shields.io/badge/Python-3.12+-blue)
![PyQt6](https://img.shields.io/badge/PyQt-6.7-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)

## 功能

- 💹 **实时行情** — 通过 WebSocket 直连 Bybit，价格变动即推送到桌面
- 🪟 **无边框悬浮窗** — 精简的常驻窗口，始终置顶，不遮挡视线
- 🔴🟢 **涨跌颜色提示** — 上涨/下跌分别以不同颜色高亮，一目了然
- ⚙️ **可视化设置面板** — 透明度、字号、字体颜色、涨跌颜色、背景色全部可调
- 🖱️ **鼠标穿透** — 开启后悬浮窗不再拦截点击操作，方便交易时紧盯行情
- 📌 **拖拽移动** — 按住悬浮窗任意位置拖到屏幕任意角落
- 📋 **系统托盘** — 最小化到托盘，右键即可打开设置或退出

## 截图

```
┌─────────────────────┐
│ BTC: 63,452.80     │  ← 白色/绿色/红色
│ ETH:  3,128.45     │
└─────────────────────┘
    ↕ 拖拽移动  |  右键打开菜单
```

## 安装

### 下载 .deb 包（Linux）

```bash
sudo dpkg -i price-monitor_1.0.0_amd64.deb
sudo apt --fix-broken install   # 如果提示依赖缺失
```

安装后在应用菜单搜索 "Price Monitor"，或终端直接运行：

```bash
BybitTicker
```

### 从源码运行

```bash
# 1. 克隆项目
git clone <your-repo-url> && cd price-monitor

# 2. 创建虚拟环境并安装依赖
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. 运行
python main.py
```

## 使用说明

| 操作 | 说明 |
|------|------|
| **拖拽** | 鼠标左键按住悬浮窗拖动到任意位置 |
| **右键菜单** | 打开设置面板 / 开启鼠标穿透 / 退出程序 |
| **托盘图标** | 右键托盘图标 → 设置 / 解除穿透 / 退出 |
| **设置面板** | 调整透明度(10%–100%)、字号(8–72)、颜色等 |

配置自动保存到 `config.json`，下次启动时恢复。

### 鼠标穿透模式

开启后悬浮窗不再响应鼠标事件，适合嵌入交易界面使用。如需恢复：

- **Windows / 托盘可用时**：右键系统托盘图标 → "关闭鼠标穿透"
- **如果托盘不可用**：删除或编辑 `config.json`，将 `click_through` 改为 `false` 后重启程序

## 技术栈

| 模块 | 用途 |
|------|------|
| PyQt6 | GUI 框架：窗口、标签、托盘、设置对话框 |
| websocket-client | 连接 Bybit WebSocket 行情推送 |
| PyInstaller | 打包为独立可执行文件 |

## 项目结构

```
price-monitor/
├── main.py              # 主程序：窗口、托盘、设置面板
├── bybit_ws.py           # WebSocket 线程：订阅并接收价格数据
├── config.json           # 用户配置文件（运行时自动生成）
├── requirements.txt      # Python 依赖
├── BybitTicker.spec      # PyInstaller 打包配置
└── README.md
```

## 打包

```bash
# 编译为独立可执行文件
pyinstaller BybitTicker.spec --noconfirm

# 打包为 .deb（需要先编译）
mkdir -p deb_root/DEBIAN deb_root/usr/local/bin deb_root/usr/share/applications
cp dist/BybitTicker deb_root/usr/local/bin/
# ... 放入 control 文件、.desktop 文件 ...
dpkg-deb --root-owner-group --build deb_root price-monitor_1.0.0_amd64.deb
```

## License

MIT — 详见 [LICENSE](LICENSE)
