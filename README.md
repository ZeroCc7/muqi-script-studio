# 幕启 Script Studio

面向短剧创作的 AI 剧本工作台。项目提供从作品需求、故事大纲、世界观、角色设定、分集规划到正文创作的 6 步流程，支持流式 AI 生成、内容打磨、项目持久化和图片附件管理。

## 功能概览

- 作品需求对话：通过 AI 对话整理故事方向、题材、人物和爽点。
- 故事大纲生成：生成多集短剧结构，并支持继续讨论后重新生成。
- 世界观与角色设定：沉淀设定文档、角色卡和角色概念图提示词。
- 分集规划与正文创作：按集规划剧情，再生成可编辑的剧本正文。
- 图片与附件：支持本地附件存储，也可继续接入 Supabase Storage。
- 项目保存：优先使用 PostgreSQL / Supabase，数据库不可用时前端可回落到本地缓存。

## 技术栈

- 前端：Vanilla JS + CSS，无构建步骤。
- 后端：FastAPI + Uvicorn。
- 桌面端：pywebview + 本地 FastAPI 服务。
- 数据库：PostgreSQL，或 Supabase。
- AI：OpenAI-compatible Chat Completions SSE streaming。
- 图像：DashScope 或 OpenAI-compatible image endpoint。

## 快速开始

### 1. 创建虚拟环境

```bash
python -m venv venv
```

Windows PowerShell：

```powershell
.\venv\Scripts\Activate.ps1
```

macOS / Linux：

```bash
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制示例配置：

```bash
cp .env.example .env
```

Windows PowerShell 可直接复制文件：

```powershell
Copy-Item .env.example .env
```

至少需要配置：

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL_ID=gpt-4o
```

推荐配置 PostgreSQL：

```env
DATABASE_URL=postgresql://postgres:password@127.0.0.1:5432/muqi
```

如果暂时不接数据库，项目仍可使用浏览器本地缓存体验主要流程。

### 4. 启动 Web 服务

```bash
uvicorn server:app --reload
```

浏览器打开：

```text
http://127.0.0.1:8000
```

### 5. 启动桌面应用

桌面版会自动启动本地 FastAPI 服务，并在独立应用窗口中打开界面：

```bash
python desktop.py
```

打包后的 Windows / macOS 应用图标使用 `images/logo.png` 派生的 `images/app-icon.ico` 和 `images/app-icon.icns`。

首次打开如果缺少 API Key，可在右上角“设置”中配置 `.env` 内容。桌面应用会把用户配置写入用户目录，不写入安装目录：

```text
Windows: %APPDATA%\Muqi Script Studio\.env
macOS:   ~/Library/Application Support/Muqi Script Studio/.env
```

保存设置后需要重启应用，新的配置才会完整生效。

## 数据库初始化

使用本地 PostgreSQL 时，先创建数据库，再执行初始化脚本：

```bash
psql "postgresql://postgres:password@127.0.0.1:5432/muqi" -f db/init_postgres.sql
```

如果使用 Supabase，按 `.env.example` 中的 `SUPABASE_URL`、`SUPABASE_SECRET_KEY` 和 `SUPABASE_BUCKET` 配置即可。

## 附件存储

默认使用本地附件存储：

```env
ATTACHMENT_STORAGE=local
UPLOAD_DIR=uploads
UPLOAD_URL_PREFIX=/uploads
```

Web 模式下，`UPLOAD_DIR` 默认相对项目目录。桌面模式下，`desktop.py` 会默认把上传文件放到用户配置目录的 `uploads` 子目录：

```text
Windows: %APPDATA%\Muqi Script Studio\uploads
macOS:   ~/Library/Application Support/Muqi Script Studio/uploads
```

如果需要云端附件，可改用 Supabase Storage：

```env
ATTACHMENT_STORAGE=supabase
SUPABASE_URL=https://xxxx.supabase.co
SUPABASE_SECRET_KEY=sb_secret_your_key_here
SUPABASE_BUCKET=character-images
```

## 项目流程

```text
作品需求 -> 故事大纲 -> 世界观 -> 角色设定 -> 分集规划 -> 正文创作
```

每个 AI 打磨步骤采用“右侧对话讨论 -> 确认重新生成 -> 替换内容”的模式，方便先明确修改意见，再生成完整版本。

## 常用命令

```bash
# 启动后端和静态页面
uvicorn server:app --reload

# 启动桌面应用
python desktop.py

# 运行命令行旧入口
python main.py
```

`main.py` 是早期命令行入口，当前主要开发和使用入口是 Web 界面或桌面应用。

桌面应用打包命令见 `docs/desktop-app.md`。

## 环境要求

- Python 3.10+
- OpenAI-compatible API Key
- 可选：PostgreSQL 或 Supabase
- 可选：DashScope API Key，用于图像生成
- 桌面应用：Windows WebView2 或 macOS 系统 WebKit
