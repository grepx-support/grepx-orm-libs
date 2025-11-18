"""Setup script for ORM library"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README if it exists
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="ormlib",
    version="0.1.0",
    description="Unified ORM library for SQLite, PostgreSQL, MongoDB, and more",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/ormlib",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        # core dependencies
        # Note: sqlitelib should be installed separately or included
    ],
    extras_require={
        "postgresql": [
            "psycopg2-binary>=2.9.0",
        ],
        "mongodb": [
            "pymongo>=4.0.0",
        ],
        "all": [
            "psycopg2-binary>=2.9.0",
            "pymongo>=4.0.0",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Database",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    entry_points={
        "console_scripts": [
            "ormlib-cli=ormlib.Utilities.cli:main",
        ],
    },
)

