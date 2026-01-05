"""
Arabic Calligraphy Extractor - Setup
"""

from setuptools import setup, find_packages
from pathlib import Path

# README'yi oku
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="arabic-calligraphy-extractor",
    version="2.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered Arabic calligraphy text extractor with Quran verse detection",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/arabic-calligraphy-extractor",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "anthropic>=0.40.0",
        "python-dotenv>=1.0.0",
        "PyYAML>=6.0.1",
        "Pillow>=10.0.0",
        "openpyxl>=3.1.0",
        "pandas>=2.0.0",
        "tqdm>=4.65.0",
        "colorama>=0.4.6",
    ],
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-cov>=4.0.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
            'mypy>=1.0.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'calligraphy-extract=main:main',
        ],
    },
    include_package_data=True,
    keywords=[
        'arabic',
        'calligraphy',
        'ocr',
        'ai',
        'claude',
        'anthropic',
        'quran',
        'islamic-art',
        'text-extraction',
        'image-processing',
    ],
)
