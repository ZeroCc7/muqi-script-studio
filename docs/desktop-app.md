# 桌面应用打包说明

本项目的桌面版采用 `pywebview + FastAPI`：

- `desktop.py` 启动本地 FastAPI 服务。
- 桌面窗口通过系统 WebView 打开本地地址。
- 用户配置写入用户目录下的 `.env`，不写入安装目录。
- 应用图标使用 `images/logo.png` 派生的 `images/app-icon.ico` 和 `images/app-icon.icns`。

## 本地运行

```powershell
pip install -r requirements.txt
python desktop.py
```

Windows 使用 WebView2；macOS 使用系统 WebKit。

## 用户配置文件

Windows:

```text
%APPDATA%\Muqi Script Studio\.env
```

macOS:

```text
~/Library/Application Support/Muqi Script Studio/.env
```

应用启动时先读取项目根目录 `.env`，再读取用户配置文件。用户配置优先生效。

## Windows 打包

在 Windows 上执行：

```powershell
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --windowed --name "Muqi Script Studio" `
  --icon "images/app-icon.ico" `
  --add-data "index.html;." `
  --add-data "app.js;." `
  --add-data "styles.css;." `
  --add-data "images;images" `
  --add-data "lib;lib" `
  desktop.py
```

产物位于：

```text
dist\Muqi Script Studio\Muqi Script Studio.exe
```

## macOS 打包

在 macOS 上执行：

```bash
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --windowed --name "Muqi Script Studio" \
  --icon "images/app-icon.icns" \
  --add-data "index.html:." \
  --add-data "app.js:." \
  --add-data "styles.css:." \
  --add-data "images:images" \
  --add-data "lib:lib" \
  desktop.py
```

产物位于：

```text
dist/Muqi Script Studio.app
```

## 注意

- 不要把真实 API Key 预置进安装包。
- 保存设置后需要重启应用，新的 `.env` 才会被 OpenAI 客户端完整加载。
- 如果使用本地附件存储，桌面入口默认把上传文件放到用户配置目录的 `uploads` 子目录。
