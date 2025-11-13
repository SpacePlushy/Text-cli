"""
Setup configuration for anon-sms-cli
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the long description from README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name='anonsms-cli',
    version='1.0.0',
    author='anon-sms-cli',
    description='Anonymous SMS CLI tool with multiple number management',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/anon-sms-cli',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Communications :: Chat',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    python_requires='>=3.8',
    install_requires=[
        'pytextnow>=1.0.0',
    ],
    entry_points={
        'console_scripts': [
            'anonsms=anonsms.cli:main',
        ],
    },
    keywords='sms textnow cli anonymous messaging',
    project_urls={
        'Bug Reports': 'https://github.com/yourusername/anon-sms-cli/issues',
        'Source': 'https://github.com/yourusername/anon-sms-cli',
    },
)
