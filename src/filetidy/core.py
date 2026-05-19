#!/usr/bin/env python3
"""
FileTidy Core Module
核心模块 - 文件整理引擎
"""

import os
import json
import hashlib
import shutil
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Tuple, Optional, Callable


class FileClassifier:
    """智能文件分类器"""
    
    # 文件类型映射
    FILE_CATEGORIES = {
        'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico', '.raw', '.cr2', '.nef'],
        'documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv'],
        'videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpg', '.mpeg'],
        'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.opus'],
        'archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.iso'],
        'code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.h', '.go', '.rs', '.ts', '.jsx', '.tsx', '.json', '.xml', '.yaml', '.yml'],
        'executables': ['.exe', '.msi', '.dmg', '.pkg', '.deb', '.rpm', '.appimage', '.sh', '.bat'],
        'fonts': ['.ttf', '.otf', '.woff', '.woff2', '.eot'],
        'data': ['.db', '.sqlite', '.sql', '.json', '.xml', '.csv', '.log']
    }
    
    def __init__(self):
        self.stats = defaultdict(int)
    
    def get_category(self, file_path: Path) -> str:
        """根据文件扩展名获取分类"""
        ext = file_path.suffix.lower()
        for category, extensions in self.FILE_CATEGORIES.items():
            if ext in extensions:
                return category
        return 'others'
    
    def get_date_folder(self, file_path: Path, date_format: str = '%Y-%m') -> str:
        """根据文件修改时间获取日期文件夹"""
        try:
            mtime = file_path.stat().st_mtime
            return datetime.fromtimestamp(mtime).strftime(date_format)
        except (OSError, ValueError):
            return 'unknown'
    
    def get_size_category(self, file_path: Path) -> str:
        """根据文件大小获取分类"""
        try:
            size = file_path.stat().st_size
            if size < 1024:
                return 'tiny'
            elif size < 1024 * 1024:
                return 'small'
            elif size < 10 * 1024 * 1024:
                return 'medium'
            elif size < 100 * 1024 * 1024:
                return 'large'
            else:
                return 'huge'
        except OSError:
            return 'unknown'


class DuplicateDetector:
    """重复文件检测器"""
    
    def __init__(self, progress_callback: Optional[Callable] = None):
        self.progress_callback = progress_callback
        self.file_hashes: Dict[str, List[Path]] = defaultdict(list)
    
    def calculate_hash(self, file_path: Path, block_size: int = 65536) -> Optional[str]:
        """计算文件MD5哈希"""
        try:
            hasher = hashlib.md5()
            with open(file_path, 'rb') as f:
                while chunk := f.read(block_size):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except (IOError, OSError, PermissionError):
            return None
    
    def quick_hash(self, file_path: Path) -> Optional[str]:
        """快速哈希 - 只读取文件前4KB"""
        try:
            hasher = hashlib.md5()
            with open(file_path, 'rb') as f:
                hasher.update(f.read(4096))
            # 添加文件大小到哈希
            hasher.update(str(file_path.stat().st_size).encode())
            return hasher.hexdigest()
        except (IOError, OSError, PermissionError):
            return None
    
    def scan_directory(self, directory: Path, recursive: bool = True, 
                       min_size: int = 0, extensions: Optional[List[str]] = None) -> Dict[str, List[Path]]:
        """扫描目录查找重复文件"""
        self.file_hashes.clear()
        
        files_to_check = []
        pattern = '**/*' if recursive else '*'
        
        for file_path in directory.glob(pattern):
            if file_path.is_file():
                try:
                    if extensions and file_path.suffix.lower() not in extensions:
                        continue
                    
                    file_size = file_path.stat().st_size
                    if file_size < min_size:
                        continue
                    
                    files_to_check.append(file_path)
                except (OSError, PermissionError):
                    continue
        
        # 第一阶段：快速哈希分组
        quick_hash_groups: Dict[str, List[Path]] = defaultdict(list)
        for i, file_path in enumerate(files_to_check):
            if self.progress_callback:
                self.progress_callback(i + 1, len(files_to_check) * 2, f"快速扫描: {file_path.name}")
            
            file_hash = self.quick_hash(file_path)
            if file_hash:
                quick_hash_groups[file_hash].append(file_path)
        
        # 第二阶段：完整哈希验证
        duplicates = {}
        processed = len(files_to_check)
        
        for quick_hash, file_group in quick_hash_groups.items():
            if len(file_group) > 1:  # 只有快速哈希相同的才进行完整哈希
                for file_path in file_group:
                    if self.progress_callback:
                        processed += 1
                        self.progress_callback(processed, len(files_to_check) * 2, f"深度验证: {file_path.name}")
                    
                    full_hash = self.calculate_hash(file_path)
                    if full_hash:
                        self.file_hashes[full_hash].append(file_path)
        
        # 收集真正的重复文件
        for file_hash, file_list in self.file_hashes.items():
            if len(file_list) > 1:
                duplicates[file_hash] = file_list
        
        return duplicates


class StorageAnalyzer:
    """存储空间分析器"""
    
    def __init__(self, progress_callback: Optional[Callable] = None):
        self.progress_callback = progress_callback
    
    def analyze_directory(self, directory: Path, recursive: bool = True) -> Dict:
        """分析目录存储使用情况"""
        stats = {
            'total_files': 0,
            'total_dirs': 0,
            'total_size': 0,
            'by_category': defaultdict(lambda: {'count': 0, 'size': 0}),
            'by_extension': defaultdict(lambda: {'count': 0, 'size': 0}),
            'largest_files': [],
            'oldest_files': [],
            'recent_files': []
        }
        
        classifier = FileClassifier()
        all_files = []
        
        pattern = '**/*' if recursive else '*'
        
        for file_path in directory.glob(pattern):
            try:
                if file_path.is_file():
                    file_stat = file_path.stat()
                    file_size = file_stat.st_size
                    file_mtime = file_stat.st_mtime
                    
                    stats['total_files'] += 1
                    stats['total_size'] += file_size
                    
                    category = classifier.get_category(file_path)
                    stats['by_category'][category]['count'] += 1
                    stats['by_category'][category]['size'] += file_size
                    
                    ext = file_path.suffix.lower() or '(no extension)'
                    stats['by_extension'][ext]['count'] += 1
                    stats['by_extension'][ext]['size'] += file_size
                    
                    all_files.append({
                        'path': file_path,
                        'size': file_size,
                        'mtime': file_mtime
                    })
                    
                    if self.progress_callback and stats['total_files'] % 100 == 0:
                        self.progress_callback(stats['total_files'], 0, f"分析中: {file_path.name}")
                        
                elif file_path.is_dir():
                    stats['total_dirs'] += 1
                    
            except (OSError, PermissionError):
                continue
        
        # 排序获取最大、最旧、最新的文件
        if all_files:
            stats['largest_files'] = sorted(all_files, key=lambda x: x['size'], reverse=True)[:10]
            stats['oldest_files'] = sorted(all_files, key=lambda x: x['mtime'])[:10]
            stats['recent_files'] = sorted(all_files, key=lambda x: x['mtime'], reverse=True)[:10]
        
        return stats
    
    @staticmethod
    def format_size(size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"


class FileOrganizer:
    """文件整理器"""
    
    def __init__(self, dry_run: bool = True, progress_callback: Optional[Callable] = None):
        self.dry_run = dry_run
        self.progress_callback = progress_callback
        self.operations: List[Dict] = []
        self.errors: List[Dict] = []
    
    def organize_by_type(self, source_dir: Path, target_dir: Optional[Path] = None) -> List[Dict]:
        """按文件类型整理"""
        if target_dir is None:
            target_dir = source_dir
        
        classifier = FileClassifier()
        operations = []
        
        for file_path in source_dir.glob('*'):
            if file_path.is_file():
                category = classifier.get_category(file_path)
                dest_folder = target_dir / category
                dest_path = dest_folder / file_path.name
                
                operation = {
                    'type': 'move',
                    'source': file_path,
                    'destination': dest_path,
                    'category': category
                }
                
                if self.dry_run:
                    operation['status'] = 'simulated'
                else:
                    try:
                        dest_folder.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(file_path), str(dest_path))
                        operation['status'] = 'completed'
                    except Exception as e:
                        operation['status'] = 'failed'
                        operation['error'] = str(e)
                        self.errors.append(operation)
                
                operations.append(operation)
                
                if self.progress_callback:
                    self.progress_callback(len(operations), 0, f"整理: {file_path.name}")
        
        self.operations.extend(operations)
        return operations
    
    def organize_by_date(self, source_dir: Path, target_dir: Optional[Path] = None,
                         date_format: str = '%Y-%m') -> List[Dict]:
        """按日期整理"""
        if target_dir is None:
            target_dir = source_dir
        
        classifier = FileClassifier()
        operations = []
        
        for file_path in source_dir.rglob('*'):
            if file_path.is_file():
                date_folder = classifier.get_date_folder(file_path, date_format)
                dest_folder = target_dir / date_folder
                dest_path = dest_folder / file_path.name
                
                # 处理重名
                counter = 1
                original_dest = dest_path
                while dest_path.exists() and not self.dry_run:
                    stem = original_dest.stem
                    suffix = original_dest.suffix
                    dest_path = dest_folder / f"{stem}_{counter}{suffix}"
                    counter += 1
                
                operation = {
                    'type': 'move',
                    'source': file_path,
                    'destination': dest_path,
                    'date_folder': date_folder
                }
                
                if self.dry_run:
                    operation['status'] = 'simulated'
                else:
                    try:
                        dest_folder.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(file_path), str(dest_path))
                        operation['status'] = 'completed'
                    except Exception as e:
                        operation['status'] = 'failed'
                        operation['error'] = str(e)
                        self.errors.append(operation)
                
                operations.append(operation)
                
                if self.progress_callback and len(operations) % 10 == 0:
                    self.progress_callback(len(operations), 0, f"整理: {file_path.name}")
        
        self.operations.extend(operations)
        return operations
    
    def clean_empty_dirs(self, directory: Path) -> List[Dict]:
        """清理空目录"""
        operations = []
        
        for dir_path in sorted(directory.rglob('*'), key=lambda x: len(x.parts), reverse=True):
            if dir_path.is_dir():
                try:
                    # 检查目录是否为空
                    contents = list(dir_path.iterdir())
                    if not contents:
                        operation = {
                            'type': 'remove_dir',
                            'path': dir_path
                        }
                        
                        if self.dry_run:
                            operation['status'] = 'simulated'
                        else:
                            try:
                                dir_path.rmdir()
                                operation['status'] = 'completed'
                            except Exception as e:
                                operation['status'] = 'failed'
                                operation['error'] = str(e)
                                self.errors.append(operation)
                        
                        operations.append(operation)
                except (OSError, PermissionError):
                    continue
        
        self.operations.extend(operations)
        return operations
    
    def remove_duplicates(self, duplicates: Dict[str, List[Path]], 
                          keep_strategy: str = 'first') -> List[Dict]:
        """删除重复文件"""
        operations = []
        
        for file_hash, file_list in duplicates.items():
            if keep_strategy == 'first':
                files_to_remove = file_list[1:]
            elif keep_strategy == 'last':
                files_to_remove = file_list[:-1]
            elif keep_strategy == 'largest':
                largest = max(file_list, key=lambda x: x.stat().st_size)
                files_to_remove = [f for f in file_list if f != largest]
            else:
                files_to_remove = file_list[1:]
            
            for file_path in files_to_remove:
                operation = {
                    'type': 'remove',
                    'path': file_path,
                    'hash': file_hash
                }
                
                if self.dry_run:
                    operation['status'] = 'simulated'
                else:
                    try:
                        file_path.unlink()
                        operation['status'] = 'completed'
                    except Exception as e:
                        operation['status'] = 'failed'
                        operation['error'] = str(e)
                        self.errors.append(operation)
                
                operations.append(operation)
                
                if self.progress_callback:
                    self.progress_callback(len(operations), 0, f"删除: {file_path.name}")
        
        self.operations.extend(operations)
        return operations
