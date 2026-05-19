#!/usr/bin/env python3
"""
FileTidy CLI Module
命令行接口模块
"""

import sys
import argparse
import json
from pathlib import Path
from typing import Optional

from .core import FileClassifier, DuplicateDetector, StorageAnalyzer, FileOrganizer
from .tui import TUI


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog='filetidy',
        description='🗂️  FileTidy - 轻量级智能文件整理引擎 | Lightweight Intelligent File Organization Engine',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例 Examples:
  %(prog)s organize ~/Downloads --by-type          # 按类型整理下载文件夹
  %(prog)s organize ~/Photos --by-date             # 按日期整理照片
  %(prog)s duplicates ~/Documents --delete         # 查找并删除重复文件
  %(prog)s analyze ~/Projects                      # 分析项目存储情况
  %(prog)s clean ~/Downloads --empty-dirs          # 清理空目录
  %(prog)s --interactive                           # 启动交互式TUI界面
        """
    )
    
    parser.add_argument(
        '-v', '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )
    
    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='启动交互式TUI界面 | Launch interactive TUI mode'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        help='模拟运行模式（默认）| Dry run mode (default)'
    )
    
    parser.add_argument(
        '--execute',
        action='store_true',
        help='实际执行操作（非模拟）| Actually execute operations'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令 Available commands')
    
    # organize 命令
    organize_parser = subparsers.add_parser(
        'organize',
        help='整理文件 | Organize files',
        description='按类型或日期整理文件'
    )
    organize_parser.add_argument('path', help='目标目录 | Target directory')
    organize_parser.add_argument(
        '--by-type',
        action='store_true',
        help='按文件类型整理 | Organize by file type'
    )
    organize_parser.add_argument(
        '--by-date',
        action='store_true',
        help='按修改日期整理 | Organize by modification date'
    )
    organize_parser.add_argument(
        '--date-format',
        default='%Y-%m',
        help='日期格式（默认: %%Y-%%m）| Date format (default: %%Y-%%m)'
    )
    organize_parser.add_argument(
        '--output',
        '-o',
        help='输出目录（默认: 原目录）| Output directory (default: same as input)'
    )
    
    # duplicates 命令
    duplicates_parser = subparsers.add_parser(
        'duplicates',
        help='查找重复文件 | Find duplicate files',
        description='扫描并处理重复文件'
    )
    duplicates_parser.add_argument('path', help='目标目录 | Target directory')
    duplicates_parser.add_argument(
        '--delete',
        action='store_true',
        help='删除重复文件（保留第一个）| Delete duplicates (keep first)'
    )
    duplicates_parser.add_argument(
        '--min-size',
        type=int,
        default=0,
        help='最小文件大小（字节）| Minimum file size in bytes'
    )
    duplicates_parser.add_argument(
        '--extensions',
        help='文件扩展名过滤（逗号分隔）| File extensions filter (comma-separated)'
    )
    
    # analyze 命令
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='分析存储 | Analyze storage',
        description='分析目录存储使用情况'
    )
    analyze_parser.add_argument('path', help='目标目录 | Target directory')
    analyze_parser.add_argument(
        '--json',
        action='store_true',
        help='以JSON格式输出 | Output as JSON'
    )
    analyze_parser.add_argument(
        '--save',
        help='保存报告到文件 | Save report to file'
    )
    
    # clean 命令
    clean_parser = subparsers.add_parser(
        'clean',
        help='清理文件 | Clean up files',
        description='清理空目录等'
    )
    clean_parser.add_argument('path', help='目标目录 | Target directory')
    clean_parser.add_argument(
        '--empty-dirs',
        action='store_true',
        help='删除空目录 | Remove empty directories'
    )
    
    return parser


def print_progress(current: int, total: int, message: str):
    """打印进度"""
    if total > 0:
        percent = (current / total) * 100
        bar_length = 30
        filled = int(bar_length * current / total)
        bar = '█' * filled + '░' * (bar_length - filled)
        print(f'\r[{bar}] {percent:.1f}% | {message}', end='', flush=True)
        if current >= total:
            print()
    else:
        print(f'  → {message}')


def cmd_organize(args) -> int:
    """执行整理命令"""
    source = Path(args.path).expanduser().resolve()
    if not source.exists():
        print(f"❌ 错误: 目录不存在 | Error: Directory not found: {source}")
        return 1
    
    if not source.is_dir():
        print(f"❌ 错误: 不是目录 | Error: Not a directory: {source}")
        return 1
    
    target = Path(args.output).expanduser().resolve() if args.output else None
    dry_run = not args.execute
    
    print(f"{'🔍 模拟模式' if dry_run else '⚡ 执行模式'} | {'Dry Run' if dry_run else 'Execute Mode'}")
    print(f"📁 源目录 | Source: {source}")
    if target:
        print(f"📂 目标目录 | Target: {target}")
    print()
    
    organizer = FileOrganizer(dry_run=dry_run, progress_callback=print_progress)
    
    if args.by_date or (not args.by_type and not args.by_date):
        print(f"📅 按日期整理 | Organizing by date...")
        operations = organizer.organize_by_date(source, target, args.date_format)
    else:
        print(f"📂 按类型整理 | Organizing by type...")
        operations = organizer.organize_by_type(source, target)
    
    print(f"\n✅ 完成 | Completed: {len(operations)} 个操作 | operations")
    
    if organizer.errors:
        print(f"⚠️  错误 | Errors: {len(organizer.errors)}")
        for error in organizer.errors[:5]:
            print(f"   - {error.get('error', 'Unknown error')}")
    
    return 0


def cmd_duplicates(args) -> int:
    """执行重复文件检测命令"""
    source = Path(args.path).expanduser().resolve()
    if not source.exists():
        print(f"❌ 错误: 目录不存在 | Error: Directory not found: {source}")
        return 1
    
    extensions = None
    if args.extensions:
        extensions = [f'.{ext.strip().lstrip(".")}' for ext in args.extensions.split(',')]
    
    print(f"🔍 扫描重复文件 | Scanning for duplicates...")
    print(f"📁 目录 | Directory: {source}")
    print()
    
    detector = DuplicateDetector(progress_callback=print_progress)
    duplicates = detector.scan_directory(source, recursive=True, 
                                          min_size=args.min_size,
                                          extensions=extensions)
    
    print(f"\n📊 结果 | Results:")
    
    if not duplicates:
        print("✨ 未发现重复文件 | No duplicates found!")
        return 0
    
    total_duplicates = sum(len(files) - 1 for files in duplicates.values())
    total_wasted = 0
    
    print(f"🗂️  发现 {len(duplicates)} 组重复文件 | Found {len(duplicates)} duplicate groups")
    print(f"📄 共 {total_duplicates} 个重复文件 | Total {total_duplicates} duplicate files")
    print()
    
    for i, (file_hash, file_list) in enumerate(duplicates.items(), 1):
        file_size = file_list[0].stat().st_size
        total_wasted += file_size * (len(file_list) - 1)
        
        print(f"  组 {i} | Group {i} ({len(file_list)} 个文件 | files, {file_size} bytes):")
        for j, file_path in enumerate(file_list):
            marker = "📌 保留 | Keep" if j == 0 else "🗑️  重复 | Duplicate"
            print(f"    {marker}: {file_path}")
        print()
    
    print(f"💾 可释放空间 | Space recoverable: {StorageAnalyzer.format_size(total_wasted)}")
    
    if args.delete:
        dry_run = not args.execute
        if dry_run:
            print(f"\n🔍 模拟删除模式 | Dry run delete mode")
        else:
            print(f"\n⚡ 正在删除重复文件 | Deleting duplicates...")
        
        organizer = FileOrganizer(dry_run=dry_run, progress_callback=print_progress)
        operations = organizer.remove_duplicates(duplicates)
        
        deleted = sum(1 for op in operations if op['status'] == 'completed')
        simulated = sum(1 for op in operations if op['status'] == 'simulated')
        
        print(f"\n✅ {'模拟' if dry_run else '已删除'} | {'Simulated' if dry_run else 'Deleted'}: {deleted if not dry_run else simulated} 个文件 | files")
    
    return 0


def cmd_analyze(args) -> int:
    """执行分析命令"""
    source = Path(args.path).expanduser().resolve()
    if not source.exists():
        print(f"❌ 错误: 目录不存在 | Error: Directory not found: {source}")
        return 1
    
    print(f"📊 分析存储 | Analyzing storage...")
    print(f"📁 目录 | Directory: {source}")
    print()
    
    analyzer = StorageAnalyzer(progress_callback=print_progress)
    stats = analyzer.analyze_directory(source)
    
    print(f"\n{'='*60}")
    print(f"📈 存储分析报告 | Storage Analysis Report")
    print(f"{'='*60}")
    
    if args.json:
        # 转换为可JSON序列化的格式
        json_stats = {
            'total_files': stats['total_files'],
            'total_dirs': stats['total_dirs'],
            'total_size': stats['total_size'],
            'total_size_formatted': StorageAnalyzer.format_size(stats['total_size']),
            'by_category': dict(stats['by_category']),
            'by_extension': dict(stats['by_extension'])
        }
        output = json.dumps(json_stats, indent=2, ensure_ascii=False)
        print(output)
        
        if args.save:
            with open(args.save, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"\n💾 报告已保存 | Report saved: {args.save}")
    else:
        print(f"\n📋 概览 | Overview:")
        print(f"  📄 文件总数 | Total files: {stats['total_files']:,}")
        print(f"  📁 目录总数 | Total directories: {stats['total_dirs']:,}")
        print(f"  💾 总大小 | Total size: {StorageAnalyzer.format_size(stats['total_size'])}")
        
        print(f"\n📂 按类型分布 | By Category:")
        for category, data in sorted(stats['by_category'].items(), 
                                      key=lambda x: x[1]['size'], reverse=True):
            percent = (data['size'] / stats['total_size'] * 100) if stats['total_size'] > 0 else 0
            print(f"  {category:12} | {data['count']:6,} files | {StorageAnalyzer.format_size(data['size']):>12} ({percent:5.1f}%)")
        
        print(f"\n🔝 最大文件 Top 5 | Largest Files:")
        for i, file_info in enumerate(stats['largest_files'][:5], 1):
            print(f"  {i}. {StorageAnalyzer.format_size(file_info['size']):>10} | {file_info['path'].name}")
        
        if args.save:
            with open(args.save, 'w', encoding='utf-8') as f:
                f.write(f"Storage Analysis Report for: {source}\n")
                f.write(f"Total Files: {stats['total_files']}\n")
                f.write(f"Total Size: {StorageAnalyzer.format_size(stats['total_size'])}\n")
            print(f"\n💾 报告已保存 | Report saved: {args.save}")
    
    return 0


def cmd_clean(args) -> int:
    """执行清理命令"""
    source = Path(args.path).expanduser().resolve()
    if not source.exists():
        print(f"❌ 错误: 目录不存在 | Error: Directory not found: {source}")
        return 1
    
    dry_run = not args.execute
    organizer = FileOrganizer(dry_run=dry_run, progress_callback=print_progress)
    
    if args.empty_dirs:
        print(f"{'🔍 模拟' if dry_run else '⚡'} 清理空目录 | {'Simulating' if dry_run else 'Cleaning'} empty directories...")
        operations = organizer.clean_empty_dirs(source)
        
        print(f"\n✅ 发现 {len(operations)} 个空目录 | Found {len(operations)} empty directories")
        
        if operations:
            for op in operations[:10]:
                print(f"  🗑️  {op['path']}")
            if len(operations) > 10:
                print(f"  ... 还有 {len(operations) - 10} 个 | and {len(operations) - 10} more")
    else:
        print("ℹ️  请指定清理选项，如 --empty-dirs")
        return 1
    
    return 0


def main(args: Optional[list] = None) -> int:
    """主入口函数"""
    parser = create_parser()
    parsed_args = parser.parse_args(args)
    
    # 如果没有命令，显示帮助或启动TUI
    if not parsed_args.command and not parsed_args.interactive:
        parser.print_help()
        return 0
    
    # 启动交互式TUI
    if parsed_args.interactive:
        tui = TUI()
        return tui.run()
    
    # 执行命令
    command_map = {
        'organize': cmd_organize,
        'duplicates': cmd_duplicates,
        'analyze': cmd_analyze,
        'clean': cmd_clean
    }
    
    if parsed_args.command in command_map:
        return command_map[parsed_args.command](parsed_args)
    else:
        parser.print_help()
        return 0


if __name__ == '__main__':
    sys.exit(main())
