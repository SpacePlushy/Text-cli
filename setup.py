"""
Setup configuration for Anonymous SMS CLI.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    requirements = [
        line.strip()
        for line in requirements_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="anonsms-cli",
    version="1.0.0",
    author="Anonymous SMS CLI Contributors",
    author_email="",
    description="A command-line tool for sending SMS messages via TextNow with multi-number support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/anon-sms-cli",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Communications :: Telephony",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Environment :: Console",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "anonsms=anonsms.cli:main",
        ],
    },
    include_package_data=True,
    keywords="sms textnow cli anonymous messaging phone",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/anon-sms-cli/issues",
        "Source": "https://github.com/yourusername/anon-sms-cli",
    },
)
