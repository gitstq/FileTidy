#!/usr/bin/env python3
"""
FileTidy Setup Script
安装脚本
"""

from setuptools import setup, find_packages
import os

# 读取README
readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
long_description = ''
if os.path.exists(readme_path):
    with open(readme_path, 'r', encoding='utf-8') as f:
        long_description = f.read()

setup(
    name='filetidy',
    version='1.0.0',
    description='轻量级智能文件整理引擎 | Lightweight Intelligent File Organization Engine',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='gitstq',
    author_email='',
    url='https://github.com/gitstq/filetidy',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    python_requires='>=3.8',
    entry_points={
        'console_scripts': [
            'filetidy=filetidy.cli:main',
        ],
    },
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Intended Audience :: Developers',
        'Intended Audience :: End Users/Desktop',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: System :: Filesystems',
        'Topic :: Utilities',
        'Topic :: System :: Systems Administration',
    ],
    keywords='file organizer file-manager duplicate-finder storage-analysis cleanup tool cli',
    project_urls={
        'Bug Reports': 'https://github.com/gitstq/filetidy/issues',
        'Source': 'https://github.com/gitstq/filetidy',
    },
)
