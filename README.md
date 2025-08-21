# 桌面文件整理工具 (Desktop Clear)

一个基于Python的桌面文件整理工具，能够按文件类型自动将桌面上的非程序图标文件整理到对应的文件夹中。支持通过YAML配置文件自定义文件类型映射规则。

## ✨ 功能特色

-   🗂️ **智能分类**：根据文件扩展名自动识别文件类型
-   ⚙️ **灵活配置**：支持YAML配置文件自定义文件类型映射
-   🛡️ **安全保护**：排除程序文件（.exe、.lnk等），避免误移动重要文件
-   👀 **预览模式**：支持dry-run模式，预览整理效果而不实际移动文件
-   🎨 **彩色输出**：使用彩色终端输出，清晰显示操作状态
-   📊 **详细统计**：显示移动、跳过、错误文件的详细统计信息
-   🖥️ **跨平台**：支持Windows、macOS、Linux系统

## 🚀 快速开始

### 安装依赖

确保您的系统已安装Python 3.10+和uv包管理器。

```bash
# 克隆项目
git clone <repository-url>
cd desktop-clear

# 使用uv安装依赖
uv sync
```

### 基本使用

```bash
# 预览模式 - 查看会移动哪些文件，但不实际移动
python main.py --dry-run

# 正式运行 - 开始整理桌面文件
python main.py

# 显示详细输出
python main.py --verbose

# 使用自定义配置文件
python main.py --config my_config.yaml

# 指定桌面路径
python main.py --desktop /path/to/desktop
```

### 安装为命令行工具

```bash
# 安装到系统
uv pip install -e .

# 现在可以直接使用命令
desktop-clear --help
desktop-clear --dry-run
```

## 📋 配置文件

项目使用`config.yaml`文件进行配置。您可以根据需要修改文件类型映射规则。

### 配置文件结构

```yaml
file_type_mapping:
    # 图片文件
    images:
        folder: 'Images'
        extensions:
            - '.jpg'
            - '.jpeg'
            - '.png'
            # ... 更多扩展名

    # 文档文件
    documents:
        folder: 'Documents'
        extensions:
            - '.pdf'
            - '.doc'
            - '.docx'
            # ... 更多扩展名

    # 可执行文件（不移动）
    executables:
        folder: null # null表示不移动这类文件
        extensions:
            - '.exe'
            - '.msi'
            # ... 更多扩展名

settings:
    desktop_path: 'auto' # 自动检测桌面路径
    create_folders: true # 自动创建目标文件夹
    overwrite_existing: false # 不覆盖已存在的文件
    verbose: true # 显示详细日志

    # 排除的文件夹
    exclude_folders:
        - 'Recycle Bin'
        - '$RECYCLE.BIN'
        # ... 更多排除项

    # 排除的文件模式
    exclude_files:
        - 'desktop.ini'
        - 'Thumbs.db'
        - '*.lnk' # 快捷方式文件
        # ... 更多排除项
```

### 默认文件类型映射

-   **Images** 📸：jpg, jpeg, png, gif, bmp, tiff, svg, webp, ico, raw
-   **Documents** 📄：pdf, doc, docx, xls, xlsx, ppt, pptx, txt, rtf, odt, ods, odp
-   **Videos** 🎬：mp4, avi, mkv, mov, wmv, flv, webm, m4v, 3gp, mpeg, mpg
-   **Audio** 🎵：mp3, wav, flac, aac, ogg, wma, m4a, opus
-   **Archives** 📦：zip, rar, 7z, tar, gz, bz2, xz, tar.gz, tar.bz2
-   **Code** 💻：py, js, html, css, java, cpp, c, h, cs, php, rb, go, rust, swift, kt, scala, json, xml, yaml, yml, sql

**注意**：可执行文件（exe, msi等）默认配置为不移动，以确保系统安全。

## 🛠️ 命令行选项

```
选项:
  -c, --config PATH     配置文件路径 (默认: config.yaml)
  -d, --desktop PATH    桌面路径 (默认: 自动检测)
  --dry-run            预览模式，不实际移动文件
  -v, --verbose        显示详细输出
  --help              显示帮助信息
```

## 📁 使用示例

### 示例1：预览整理效果

```bash
python main.py --dry-run --verbose
```

输出示例：

```
🗂️  桌面文件整理工具
==================================================
配置文件: D:\workspace\desktop-clear\config.yaml
桌面路径: C:\Users\用户名\Desktop
预览模式已启用

创建文件夹: Images
[预览] photo.jpg -> Images/
[预览] document.pdf -> Documents/
跳过排除文件: desktop.ini
跳过排除文件: 程序快捷方式.lnk

整理完成统计:
移动文件: 15
跳过文件: 3
错误文件: 0
```

### 示例2：自定义配置

创建自定义配置文件`my_config.yaml`：

```yaml
file_type_mapping:
    work_docs:
        folder: 'Work Documents'
        extensions:
            - '.docx'
            - '.xlsx'
            - '.pptx'

    personal_photos:
        folder: 'Personal Photos'
        extensions:
            - '.jpg'
            - '.png'

settings:
    create_folders: true
    overwrite_existing: false
    verbose: true
    exclude_files:
        - '*.lnk'
        - 'desktop.ini'
```

使用自定义配置：

```bash
python main.py --config my_config.yaml
```

## 🔒 安全特性

-   **排除系统文件**：自动跳过系统重要文件如desktop.ini、Thumbs.db等
-   **排除快捷方式**：默认不移动.lnk快捷方式文件，避免破坏桌面布局
-   **排除可执行文件**：默认不移动.exe等可执行文件，确保程序正常运行
-   **文件冲突处理**：当目标位置已存在同名文件时，默认跳过而非覆盖
-   **预览模式**：提供dry-run选项，可以预览操作而不实际执行

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个工具！

## 📄 许可证

本项目采用MIT许可证。详见LICENSE文件。

## 🛠️ 技术栈

-   **Python 3.10+**：主要编程语言
-   **Click**：命令行界面框架
-   **PyYAML**：YAML配置文件解析
-   **Colorama**：跨平台彩色终端输出
-   **uv**：现代Python包管理器

## 📞 支持

如果您在使用过程中遇到任何问题，请：

1. 查看本README文档
2. 检查配置文件格式是否正确
3. 使用`--verbose`选项查看详细日志
4. 提交Issue描述问题

---

**⚠️ 免责声明**：使用本工具前请备份重要文件。虽然工具设计了多重安全保护，但文件操作仍存在风险，请谨慎使用。
