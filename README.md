# 文字流动交互效果

这是你提供的交互式文字效果网页。

如何预览：

1. 将 `index.html` 文件在浏览器中直接打开（或右键 Open with > 浏览器）。
2. 或者在 PowerShell 中切换到该目录并运行内置 Python HTTP 服务器：

```powershell
# 进入项目目录（如当前路径）
cd "c:\Program Files (x86)\Canoe github"
# Python 3
python -m http.server 8000
# 访问 http://localhost:8000/index.html
```

说明：文件使用 p5.js。若中文显示为方块，可在 `index.html` 中替换或引入合适的中文 web 字体。
