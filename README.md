# 🗂️ FileTidy

<p align="center">
  <b>轻量级智能文件整理引擎 | Lightweight Intelligent File Organization Engine</b>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> •
  <a href="#繁體中文">繁體中文</a> •
  <a href="#english">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/platform-cross--platform-lightgrey.svg" alt="Cross Platform">
  <img src="https://img.shields.io/badge/dependencies-zero-orange.svg" alt="Zero Dependencies">
</p>

---

## 简体中文

### 🎉 项目介绍

**FileTidy** 是一个轻量级、零依赖的智能文件整理 CLI 工具，专为解决文件混乱、重复文件占用空间、存储分析困难等痛点而设计。

**灵感来源**: 在日常开发工作中，我们经常面临下载文件夹堆积如山、项目目录杂乱无章、重复文件占用大量存储空间的问题。现有的文件管理工具要么过于复杂，要么依赖众多。FileTidy 应运而生，提供一个简洁、高效、开箱即用的解决方案。

**自研差异化亮点**:
- ✅ **完全零依赖** - 仅使用 Python 标准库，单文件即可运行
- 🧠 **智能分类算法** - 基于文件内容特征的智能分类，支持 9 大类文件类型
- 🔍 **高效重复检测** - 两阶段哈希算法（快速哈希+完整哈希），快速定位重复文件
- 📊 **可视化存储分析** - 清晰的分类统计和存储占用报告
- 🌐 **完美中文支持** - 原生支持中文文件名，无乱码问题
- 🖥️ **交互式 TUI** - 美观的终端界面，无需记忆复杂命令

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📂 **智能整理** | 按文件类型（图片/文档/视频等）或修改日期自动整理 |
| 🔍 **重复检测** | 快速扫描并清理重复文件，释放存储空间 |
| 📊 **存储分析** | 详细的存储使用报告，按类型/扩展名分布统计 |
| 🧹 **空目录清理** | 一键清理空文件夹，保持目录整洁 |
| 🔄 **模拟模式** | 默认 dry-run 模式，先预览再执行，安全无忧 |
| 🌐 **跨平台** | 支持 Windows、macOS、Linux |

### 🚀 快速开始

#### 环境要求
- Python 3.8 或更高版本

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/FileTidy.git
cd FileTidy

# 安装（可选）
pip install -e .

# 或直接运行
PYTHONPATH=src python3 -m filetidy
```

#### 基本使用

```bash
# 查看帮助
filetidy --help

# 按类型整理文件夹
filetidy organize ~/Downloads --by-type

# 按日期整理照片
filetidy organize ~/Photos --by-date

# 查找重复文件（模拟模式）
filetidy duplicates ~/Documents

# 删除重复文件
filetidy duplicates ~/Documents --delete

# 分析存储使用情况
filetidy analyze ~/Projects

# 清理空目录
filetidy clean ~/Downloads --empty-dirs

# 启动交互式 TUI 界面
filetidy --interactive
```

### 📖 详细使用指南

#### 整理文件

```bash
# 按文件类型整理（图片、文档、视频等分类存放）
filetidy organize /path/to/folder --by-type

# 按修改日期整理（按年月分组）
filetidy organize /path/to/folder --by-date --date-format "%Y-%m"

# 整理到指定输出目录
filetidy organize /source/folder --by-type --output /target/folder
```

#### 查找重复文件

```bash
# 扫描重复文件
filetidy duplicates /path/to/folder

# 只扫描特定类型的文件
filetidy duplicates /path/to/folder --extensions "jpg,png,mp4"

# 设置最小文件大小（字节）
filetidy duplicates /path/to/folder --min-size 1024

# 删除重复文件（保留第一个）
filetidy duplicates /path/to/folder --delete
```

#### 存储分析

```bash
# 生成存储分析报告
filetidy analyze /path/to/folder

# 以 JSON 格式输出
filetidy analyze /path/to/folder --json

# 保存报告到文件
filetidy analyze /path/to/folder --save report.txt
```

### 💡 设计思路与迭代规划

**技术选型原因**:
- **Python 标准库**: 确保零依赖，跨平台兼容，易于部署
- **MD5 哈希**: 平衡检测速度和准确性，适合重复文件检测
- **两阶段哈希**: 快速哈希筛选 + 完整哈希验证，大幅提升扫描速度

**后续功能迭代计划**:
- [ ] 配置文件支持（YAML/JSON）
- [ ] 自定义文件分类规则
- [ ] 文件同步功能（类似 rsync）
- [ ] 定时任务支持
- [ ] 图形界面（GUI）版本

### 📦 打包与部署

```bash
# 打包为可执行文件（使用 PyInstaller）
pip install pyinstaller
pyinstaller --onefile --name filetidy src/filetidy/cli.py

# 构建 Python 包
python3 -m build

# 安装本地包
pip install dist/filetidy-1.0.0-py3-none-any.whl
```

### 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

- 提交 Issue 请描述清楚问题和复现步骤
- 提交 PR 请确保代码通过测试，并遵循现有代码风格

### 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

## 繁體中文

### 🎉 專案介紹

**FileTidy** 是一個輕量級、零依賴的智慧檔案整理 CLI 工具，專為解決檔案混亂、重複檔案佔用空間、儲存分析困難等痛點而設計。

**自研差異化亮點**:
- ✅ **完全零依賴** - 僅使用 Python 標準庫，單檔案即可執行
- 🧠 **智慧分類演算法** - 基於檔案內容特徵的智慧分類，支援 9 大類檔案型別
- 🔍 **高效重複檢測** - 兩階段雜湊演算法，快速定位重複檔案
- 📊 **視覺化儲存分析** - 清晰的分類統計和儲存佔用報告
- 🌐 **完美中文支援** - 原生支援中文檔名，無亂碼問題

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📂 **智慧整理** | 按檔案型別或修改日期自動整理 |
| 🔍 **重複檢測** | 快速掃描並清理重複檔案 |
| 📊 **儲存分析** | 詳細的儲存使用報告 |
| 🧹 **空目錄清理** | 一鍵清理空資料夾 |
| 🔄 **模擬模式** | 預設 dry-run 模式，安全無憂 |

### 🚀 快速開始

```bash
# 安裝
git clone https://github.com/gitstq/FileTidy.git
cd FileTidy
pip install -e .

# 按型別整理檔案
filetidy organize ~/Downloads --by-type

# 查詢重複檔案
filetidy duplicates ~/Documents

# 分析儲存
filetidy analyze ~/Projects

# 啟動互動式介面
filetidy --interactive
```

### 📄 開源協議

[MIT License](LICENSE)

---

## English

### 🎉 Introduction

**FileTidy** is a lightweight, zero-dependency intelligent file organization CLI tool designed to solve file clutter, duplicate files, and storage analysis challenges.

**Differentiation Highlights**:
- ✅ **Zero Dependencies** - Pure Python standard library, single-file executable
- 🧠 **Smart Classification** - Content-based intelligent classification supporting 9 file categories
- 🔍 **Efficient Duplicate Detection** - Two-stage hashing algorithm for fast duplicate detection
- 📊 **Visual Storage Analysis** - Clear categorization statistics and storage reports
- 🌐 **Full Unicode Support** - Native support for non-ASCII filenames including Chinese

### ✨ Features

| Feature | Description |
|---------|-------------|
| 📂 **Smart Organization** | Auto-organize by file type or modification date |
| 🔍 **Duplicate Detection** | Fast scan and clean duplicate files |
| 📊 **Storage Analysis** | Detailed storage usage reports |
| 🧹 **Empty Dir Cleanup** | One-click empty folder cleanup |
| 🔄 **Dry Run Mode** | Preview before execute, safe by default |

### 🚀 Quick Start

```bash
# Install
git clone https://github.com/gitstq/FileTidy.git
cd FileTidy
pip install -e .

# Organize by type
filetidy organize ~/Downloads --by-type

# Find duplicates
filetidy duplicates ~/Documents

# Analyze storage
filetidy analyze ~/Projects

# Launch interactive TUI
filetidy --interactive
```

### 📄 License

[MIT License](LICENSE)

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
