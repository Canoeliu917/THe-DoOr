# 项目说明

本仓库包含两个部分：

- 交互式文字网页（`index.html`）
- Pygame 弹球砖块游戏脚本（`game.py`）

## 预览网页
1. 直接用浏览器打开 `index.html`。
2. 或在 PowerShell 中运行简易服务：

```powershell
cd "C:\Users\25101\UOU\THe-DoOr"
python -m http.server 8000
# 在浏览器访问 http://localhost:8000/index.html
```

网页使用 p5.js。若中文显示为方块，可在 `index.html` 中替换或引入合适的中文 web 字体。

## 运行 Pygame 游戏

### 安装依赖
在项目目录下安装：

```powershell
pip install -r requirements.txt
```

### 运行

```powershell
python game.py
```

### 操作说明
- 左右方向键：移动挡板
- 空格：释放粘性球
- R：重新开始
- Esc：返回菜单

游戏包含：道具（额外小球、加长挡板）、西部风格描边 UI、粒子效果、随机砖块图案、更悦耳提示音等。

## 分支
`feature-game-branch` 已添加 `game.py`。准备合并时可发起 PR 合并至 `main`。
