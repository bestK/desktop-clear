"""
桌面文件整理工具
按文件类型将桌面上的非程序图标文件整理到对应文件夹中
"""

import os
import shutil
import sys
import fnmatch
from pathlib import Path
from typing import Dict, List, Optional

import yaml
import click
from colorama import init, Fore, Style


# 初始化colorama
init()


def get_desktop_path() -> Path:
    """获取用户桌面路径"""
    if sys.platform == "win32":
        import winreg

        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders",
            )
            desktop_path = winreg.QueryValueEx(key, "Desktop")[0]
            winreg.CloseKey(key)
            return Path(desktop_path)
        except:
            # 备用方案
            return Path.home() / "Desktop"
    elif sys.platform == "darwin":
        return Path.home() / "Desktop"
    else:  # Linux
        return Path.home() / "Desktop"


def load_config(config_path: Path) -> Dict:
    """加载YAML配置文件"""
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        click.echo(f"{Fore.RED}配置文件未找到: {config_path}{Style.RESET_ALL}")
        sys.exit(1)
    except yaml.YAMLError as e:
        click.echo(f"{Fore.RED}配置文件格式错误: {e}{Style.RESET_ALL}")
        sys.exit(1)


def should_exclude_file(file_path: Path, exclude_patterns: List[str]) -> bool:
    """检查文件是否应该被排除"""
    file_name = file_path.name
    for pattern in exclude_patterns:
        if fnmatch.fnmatch(file_name, pattern):
            return True
    return False


def get_file_category(file_path: Path, file_type_mapping: Dict) -> Optional[str]:
    """根据文件扩展名获取文件类别"""
    file_ext = file_path.suffix.lower()

    for category, config in file_type_mapping.items():
        if file_ext in [ext.lower() for ext in config.get("extensions", [])]:
            return category

    return None


def organize_files(desktop_path: Path, config: Dict, dry_run: bool = False) -> None:
    """整理桌面文件"""
    file_type_mapping = config["file_type_mapping"]
    settings = config["settings"]

    exclude_folders = settings.get("exclude_folders", [])
    exclude_files = settings.get("exclude_files", [])
    create_folders = settings.get("create_folders", True)
    overwrite_existing = settings.get("overwrite_existing", False)
    verbose = settings.get("verbose", True)

    if not desktop_path.exists():
        click.echo(f"{Fore.RED}桌面路径不存在: {desktop_path}{Style.RESET_ALL}")
        return

    moved_count = 0
    skipped_count = 0
    error_count = 0

    # 遍历桌面上的所有文件
    for item in desktop_path.iterdir():
        # 跳过文件夹
        if item.is_dir():
            if item.name in exclude_folders:
                if verbose:
                    click.echo(
                        f"{Fore.YELLOW}跳过排除文件夹: {item.name}{Style.RESET_ALL}"
                    )
            continue

        # 跳过排除的文件
        if should_exclude_file(item, exclude_files):
            if verbose:
                click.echo(f"{Fore.YELLOW}跳过排除文件: {item.name}{Style.RESET_ALL}")
            skipped_count += 1
            continue

        # 获取文件类别
        category = get_file_category(item, file_type_mapping)
        if not category:
            if verbose:
                click.echo(f"{Fore.YELLOW}未知文件类型: {item.name}{Style.RESET_ALL}")
            skipped_count += 1
            continue

        # 获取目标文件夹
        target_folder_name = file_type_mapping[category].get("folder")
        if not target_folder_name:
            if verbose:
                click.echo(
                    f"{Fore.YELLOW}配置为不移动: {item.name} (类别: {category}){Style.RESET_ALL}"
                )
            skipped_count += 1
            continue

        target_folder = desktop_path / target_folder_name

        # 创建目标文件夹（如果不存在）
        if create_folders and not target_folder.exists():
            if not dry_run:
                target_folder.mkdir(parents=True, exist_ok=True)
            if verbose:
                click.echo(
                    f"{Fore.GREEN}创建文件夹: {target_folder_name}{Style.RESET_ALL}"
                )

        # 目标文件路径
        target_file = target_folder / item.name

        # 检查目标文件是否已存在
        if target_file.exists() and not overwrite_existing:
            if verbose:
                click.echo(
                    f"{Fore.YELLOW}文件已存在，跳过: {item.name} -> {target_folder_name}/{Style.RESET_ALL}"
                )
            skipped_count += 1
            continue

        # 移动文件
        try:
            if dry_run:
                click.echo(
                    f"{Fore.CYAN}[预览] {item.name} -> {target_folder_name}/{Style.RESET_ALL}"
                )
            else:
                shutil.move(str(item), str(target_file))
                if verbose:
                    click.echo(
                        f"{Fore.GREEN}已移动: {item.name} -> {target_folder_name}/{Style.RESET_ALL}"
                    )
            moved_count += 1
        except Exception as e:
            click.echo(f"{Fore.RED}移动文件失败 {item.name}: {e}{Style.RESET_ALL}")
            error_count += 1

    # 显示统计信息
    click.echo(f"\n{Fore.CYAN}整理完成统计:{Style.RESET_ALL}")
    click.echo(f"移动文件: {Fore.GREEN}{moved_count}{Style.RESET_ALL}")
    click.echo(f"跳过文件: {Fore.YELLOW}{skipped_count}{Style.RESET_ALL}")
    click.echo(f"错误文件: {Fore.RED}{error_count}{Style.RESET_ALL}")


@click.command()
@click.option(
    "--config", "-c", default="config.yaml", help="配置文件路径 (默认: config.yaml)"
)
@click.option("--desktop", "-d", default=None, help="桌面路径 (默认: 自动检测)")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际移动文件")
@click.option("--verbose", "-v", is_flag=True, help="显示详细输出")
def main(config: str, desktop: Optional[str], dry_run: bool, verbose: bool):
    """桌面文件整理工具

    按文件类型将桌面上的非程序图标文件整理到对应文件夹中。
    支持通过YAML配置文件自定义文件类型映射。
    """
    click.echo(f"{Fore.CYAN}🗂️  桌面文件整理工具{Style.RESET_ALL}")
    click.echo(f"{Fore.CYAN}={'='*50}{Style.RESET_ALL}")

    # 加载配置
    config_path = Path(config)
    if not config_path.is_absolute():
        config_path = Path(__file__).parent / config_path

    config_data = load_config(config_path)

    # 确定桌面路径
    if desktop:
        desktop_path = Path(desktop)
    else:
        desktop_setting = config_data["settings"].get("desktop_path", "auto")
        if desktop_setting == "auto":
            desktop_path = get_desktop_path()
        else:
            desktop_path = Path(desktop_setting)

    # 更新配置中的verbose设置
    if verbose:
        config_data["settings"]["verbose"] = True

    click.echo(f"配置文件: {config_path}")
    click.echo(f"桌面路径: {desktop_path}")
    if dry_run:
        click.echo(f"{Fore.YELLOW}预览模式已启用{Style.RESET_ALL}")
    click.echo()

    # 开始整理
    organize_files(desktop_path, config_data, dry_run)


if __name__ == "__main__":
    main()
