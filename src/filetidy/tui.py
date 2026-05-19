#!/usr/bin/env python3
"""
FileTidy TUI Module
终端用户界面模块 - 使用纯Python标准库实现
"""

import os
import sys
import shutil
from pathlib import Path
from typing import Optional, List, Tuple, Callable


class TUI:
    """终端用户界面"""
    
    # ANSI颜色代码
    COLORS = {
        'reset': '\033[0m',
        'bold': '\033[1m',
        'dim': '\033[2m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
        'bg_blue': '\033[44m',
        'bg_green': '\033[42m'
    }
    
    # 边框字符
    BOX = {
        'tl': '┌', 'tr': '┐', 'bl': '└', 'br': '┘',
        'h': '─', 'v': '│', 't': '┬', 'b': '┴',
        'l': '├', 'r': '┤', 'c': '┼'
    }
    
    def __init__(self):
        self.term_width = self._get_terminal_width()
        self.current_menu = 'main'
        self.running = True
        self.selected_option = 0
        self.menu_options = {
            'main': [
                ('📂 整理文件 | Organize Files', 'organize'),
                ('🔍 查找重复 | Find Duplicates', 'duplicates'),
                ('📊 分析存储 | Analyze Storage', 'analyze'),
                ('🧹 清理空目录 | Clean Empty Dirs', 'clean'),
                ('⚙️  设置 | Settings', 'settings'),
                ('❌ 退出 | Exit', 'exit')
            ]
        }
    
    def _get_terminal_width(self) -> int:
        """获取终端宽度"""
        try:
            return shutil.get_terminal_size().columns
        except:
            return 80
    
    def _color(self, text: str, color: str) -> str:
        """添加颜色"""
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['reset']}"
    
    def _center(self, text: str, width: int = None, fill: str = ' ') -> str:
        """居中文本"""
        if width is None:
            width = self.term_width
        return text.center(width, fill)
    
    def _clear(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def _draw_box(self, title: str = None, width: int = 60):
        """绘制边框"""
        w = min(width, self.term_width - 4)
        lines = []
        
        if title:
            title_str = f" {title} "
            title_len = len(title_str)
            left_len = (w - title_len) // 2
            right_len = w - title_len - left_len
            top = (self.BOX['tl'] + self.BOX['h'] * left_len + 
                   title_str + self.BOX['h'] * right_len + self.BOX['tr'])
        else:
            top = self.BOX['tl'] + self.BOX['h'] * w + self.BOX['tr']
        
        bottom = self.BOX['bl'] + self.BOX['h'] * w + self.BOX['br']
        
        lines.append(self._center(top))
        lines.append(self._center(self.BOX['v'] + ' ' * w + self.BOX['v']))
        lines.append(self._center(bottom))
        
        return '\n'.join(lines)
    
    def _draw_header(self):
        """绘制标题"""
        header = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🗂️  FileTidy - 轻量级智能文件整理引擎                      ║
║      Lightweight Intelligent File Organization Engine        ║
║                                                              ║
║   v1.0.0 | Zero Dependencies | Cross-Platform               ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(self._color(header, 'cyan'))
    
    def _draw_menu(self):
        """绘制菜单"""
        options = self.menu_options.get(self.current_menu, [])
        
        print()
        print(self._center(self.BOX['tl'] + self.BOX['h'] * 50 + self.BOX['tr']))
        print(self._center(self.BOX['v'] + ' ' * 50 + self.BOX['v']))
        
        for i, (label, action) in enumerate(options):
            if i == self.selected_option:
                line = f"> {self._color(label, 'bg_blue')}"
            else:
                line = f"  {label}"
            
            # 填充空格
            visible_len = len(label) + 2
            padding = 50 - visible_len
            line = line + ' ' * padding
            
            print(self._center(self.BOX['v'] + line + self.BOX['v']))
        
        print(self._center(self.BOX['v'] + ' ' * 50 + self.BOX['v']))
        print(self._center(self.BOX['bl'] + self.BOX['h'] * 50 + self.BOX['br']))
        print()
        print(self._center("使用 ↑↓ 选择，Enter 确认 | Use ↑↓ to select, Enter to confirm"))
    
    def _get_input(self, prompt: str, default: str = '') -> str:
        """获取用户输入"""
        print()
        full_prompt = f"{prompt}: "
        if default:
            full_prompt = f"{prompt} [默认: {default}]: "
        
        try:
            user_input = input(self._color(full_prompt, 'yellow')).strip()
            return user_input if user_input else default
        except (EOFError, KeyboardInterrupt):
            return default
    
    def _confirm(self, message: str) -> bool:
        """确认操作"""
        print()
        response = input(self._color(f"{message} (y/N): ", 'yellow')).strip().lower()
        return response in ('y', 'yes')
    
    def _show_message(self, message: str, color: str = 'white'):
        """显示消息"""
        print()
        print(self._center(self._color(message, color)))
        print()
        input(self._color("按 Enter 继续 | Press Enter to continue...", 'dim'))
    
    def _show_progress(self, current: int, total: int, message: str):
        """显示进度条"""
        if total > 0:
            percent = (current / total) * 100
            bar_length = 30
            filled = int(bar_length * current / total)
            bar = self._color('█' * filled, 'green') + '░' * (bar_length - filled)
            print(f'\r[{bar}] {percent:.1f}% | {message}', end='', flush=True)
            if current >= total:
                print()
    
    def _organize_files(self):
        """整理文件子菜单"""
        print()
        print(self._color("📂 整理文件 | Organize Files", 'bold'))
        print()
        
        path = self._get_input("请输入目录路径 | Enter directory path", str(Path.home() / 'Downloads'))
        path = Path(path).expanduser().resolve()
        
        if not path.exists():
            self._show_message(f"❌ 目录不存在 | Directory not found: {path}", 'red')
            return
        
        print()
        print("整理方式 | Organization method:")
        print("  1. 按文件类型 | By file type")
        print("  2. 按修改日期 | By modification date")
        
        method = self._get_input("请选择 | Select", "1")
        
        dry_run = not self._confirm("⚡ 是否实际执行？| Execute for real? (否则为模拟)")
        
        from .core import FileOrganizer
        
        organizer = FileOrganizer(dry_run=dry_run, progress_callback=self._show_progress)
        
        print()
        print(self._color(f"{'🔍 模拟' if dry_run else '⚡'} 整理中... | {'Simulating' if dry_run else 'Organizing'}...", 'blue'))
        
        if method == '2':
            operations = organizer.organize_by_date(path)
        else:
            operations = organizer.organize_by_type(path)
        
        print()
        print(self._color(f"✅ 完成 | Completed: {len(operations)} 个操作", 'green'))
        
        if organizer.errors:
            print(self._color(f"⚠️  错误 | Errors: {len(organizer.errors)}", 'yellow'))
        
        self._show_message("整理完成！| Organization complete!")
    
    def _find_duplicates(self):
        """查找重复文件"""
        print()
        print(self._color("🔍 查找重复文件 | Find Duplicate Files", 'bold'))
        print()
        
        path = self._get_input("请输入目录路径 | Enter directory path", str(Path.home()))
        path = Path(path).expanduser().resolve()
        
        if not path.exists():
            self._show_message(f"❌ 目录不存在 | Directory not found: {path}", 'red')
            return
        
        from .core import DuplicateDetector, StorageAnalyzer
        
        detector = DuplicateDetector(progress_callback=self._show_progress)
        
        print()
        print(self._color("🔍 扫描中... | Scanning...", 'blue'))
        
        duplicates = detector.scan_directory(path)
        
        print()
        if not duplicates:
            self._show_message("✨ 未发现重复文件 | No duplicates found!", 'green')
            return
        
        total_duplicates = sum(len(files) - 1 for files in duplicates.values())
        total_wasted = 0
        
        print(self._color(f"🗂️  发现 {len(duplicates)} 组重复文件", 'yellow'))
        print(self._color(f"📄 共 {total_duplicates} 个重复文件", 'yellow'))
        print()
        
        for i, (file_hash, file_list) in enumerate(duplicates.items(), 1):
            file_size = file_list[0].stat().st_size
            total_wasted += file_size * (len(file_list) - 1)
            
            print(f"  组 {i} | Group {i} ({len(file_list)} 个文件):")
            for j, file_path in enumerate(file_list):
                marker = self._color("📌 保留", 'green') if j == 0 else self._color("🗑️  重复", 'red')
                print(f"    {marker}: {file_path}")
            print()
        
        print(self._color(f"💾 可释放空间 | Space recoverable: {StorageAnalyzer.format_size(total_wasted)}", 'cyan'))
        
        if self._confirm("🗑️  是否删除重复文件？| Delete duplicates?"):
            dry_run = not self._confirm("⚡ 确认实际删除？| Confirm actual deletion?")
            
            from .core import FileOrganizer
            organizer = FileOrganizer(dry_run=dry_run, progress_callback=self._show_progress)
            operations = organizer.remove_duplicates(duplicates)
            
            print()
            print(self._color(f"✅ {'模拟' if dry_run else '已删除'} | {'Simulated' if dry_run else 'Deleted'}: {len(operations)} 个文件", 'green'))
        
        self._show_message("操作完成！| Operation complete!")
    
    def _analyze_storage(self):
        """分析存储"""
        print()
        print(self._color("📊 分析存储 | Analyze Storage", 'bold'))
        print()
        
        path = self._get_input("请输入目录路径 | Enter directory path", str(Path.home()))
        path = Path(path).expanduser().resolve()
        
        if not path.exists():
            self._show_message(f"❌ 目录不存在 | Directory not found: {path}", 'red')
            return
        
        from .core import StorageAnalyzer
        
        analyzer = StorageAnalyzer(progress_callback=self._show_progress)
        
        print()
        print(self._color("📊 分析中... | Analyzing...", 'blue'))
        
        stats = analyzer.analyze_directory(path)
        
        print()
        print(self._color("=" * 60, 'cyan'))
        print(self._color("📈 存储分析报告 | Storage Analysis Report", 'bold'))
        print(self._color("=" * 60, 'cyan'))
        
        print()
        print(self._color("📋 概览 | Overview:", 'bold'))
        print(f"  📄 文件总数 | Total files: {stats['total_files']:,}")
        print(f"  📁 目录总数 | Total directories: {stats['total_dirs']:,}")
        print(f"  💾 总大小 | Total size: {StorageAnalyzer.format_size(stats['total_size'])}")
        
        print()
        print(self._color("📂 按类型分布 | By Category:", 'bold'))
        for category, data in sorted(stats['by_category'].items(), 
                                      key=lambda x: x[1]['size'], reverse=True)[:8]:
            percent = (data['size'] / stats['total_size'] * 100) if stats['total_size'] > 0 else 0
            bar = '█' * int(percent / 5)
            print(f"  {category:12} | {data['count']:6,} files | {StorageAnalyzer.format_size(data['size']):>12} ({percent:5.1f}%) {bar}")
        
        print()
        print(self._color("🔝 最大文件 Top 5 | Largest Files:", 'bold'))
        for i, file_info in enumerate(stats['largest_files'][:5], 1):
            size_str = StorageAnalyzer.format_size(file_info['size'])
            print(f"  {i}. {size_str:>10} | {file_info['path'].name[:40]}")
        
        self._show_message("分析完成！| Analysis complete!")
    
    def _clean_empty_dirs(self):
        """清理空目录"""
        print()
        print(self._color("🧹 清理空目录 | Clean Empty Directories", 'bold'))
        print()
        
        path = self._get_input("请输入目录路径 | Enter directory path", str(Path.home()))
        path = Path(path).expanduser().resolve()
        
        if not path.exists():
            self._show_message(f"❌ 目录不存在 | Directory not found: {path}", 'red')
            return
        
        from .core import FileOrganizer
        
        dry_run = not self._confirm("⚡ 是否实际删除？| Execute for real?")
        
        organizer = FileOrganizer(dry_run=dry_run, progress_callback=self._show_progress)
        
        print()
        print(self._color(f"{'🔍 模拟' if dry_run else '⚡'} 扫描空目录... | {'Simulating' if dry_run else 'Scanning'}...", 'blue'))
        
        operations = organizer.clean_empty_dirs(path)
        
        print()
        print(self._color(f"✅ 发现 {len(operations)} 个空目录 | Found {len(operations)} empty directories", 'green'))
        
        if operations:
            for op in operations[:10]:
                print(f"  🗑️  {op['path']}")
            if len(operations) > 10:
                print(f"  ... 还有 {len(operations) - 10} 个 | and {len(operations) - 10} more")
        
        self._show_message("清理完成！| Cleanup complete!")
    
    def _settings(self):
        """设置"""
        print()
        print(self._color("⚙️  设置 | Settings", 'bold'))
        print()
        print("FileTidy v1.0.0")
        print("轻量级智能文件整理引擎")
        print("Lightweight Intelligent File Organization Engine")
        print()
        print("特性 | Features:")
        print("  ✅ 零依赖 | Zero dependencies")
        print("  ✅ 跨平台 | Cross-platform")
        print("  ✅ 支持中文 | Chinese filename support")
        print("  ✅ 智能分类 | Intelligent classification")
        print()
        self._show_message("设置完成！| Settings done!")
    
    def _handle_input(self) -> bool:
        """处理用户输入"""
        try:
            import tty
            import termios
            import select
            
            # 保存终端设置
            old_settings = termios.tcgetattr(sys.stdin)
            
            try:
                # 设置终端为原始模式
                tty.setraw(sys.stdin.fileno())
                
                # 检查是否有输入
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    char = sys.stdin.read(1)
                    
                    if char == '\x03':  # Ctrl+C
                        return False
                    elif char == '\r' or char == '\n':  # Enter
                        return True
                    elif char == '\x1b':  # Escape sequence
                        next_char = sys.stdin.read(1)
                        if next_char == '[':
                            arrow = sys.stdin.read(1)
                            if arrow == 'A':  # Up
                                self.selected_option = max(0, self.selected_option - 1)
                            elif arrow == 'B':  # Down
                                max_opt = len(self.menu_options.get(self.current_menu, [])) - 1
                                self.selected_option = min(max_opt, self.selected_option + 1)
                    elif char == 'q':  # Quit
                        return False
                    
            finally:
                # 恢复终端设置
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                
        except (ImportError, AttributeError):
            # Windows 或无法使用tty模式
            try:
                char = input(self._color("选择 (上下箭头+回车/q退出) | Select (↑↓+Enter/q to quit): ", 'yellow')).strip()
                if char.lower() == 'q':
                    return False
                try:
                    num = int(char) - 1
                    if 0 <= num < len(self.menu_options.get(self.current_menu, [])):
                        self.selected_option = num
                        return True
                except ValueError:
                    pass
            except (EOFError, KeyboardInterrupt):
                return False
        
        return None
    
    def _execute_menu_option(self):
        """执行菜单选项"""
        options = self.menu_options.get(self.current_menu, [])
        if self.selected_option < len(options):
            _, action = options[self.selected_option]
            
            if action == 'exit':
                self.running = False
            elif action == 'organize':
                self._organize_files()
            elif action == 'duplicates':
                self._find_duplicates()
            elif action == 'analyze':
                self._analyze_storage()
            elif action == 'clean':
                self._clean_empty_dirs()
            elif action == 'settings':
                self._settings()
    
    def run(self) -> int:
        """运行TUI"""
        try:
            while self.running:
                self._clear()
                self._draw_header()
                self._draw_menu()
                
                result = self._handle_input()
                
                if result is True:
                    self._execute_menu_option()
                elif result is False:
                    self.running = False
                    
        except KeyboardInterrupt:
            pass
        
        self._clear()
        print(self._color("\n👋 感谢使用 FileTidy! | Thanks for using FileTidy!\n", 'green'))
        return 0
