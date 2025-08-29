#!/usr/bin/env python3
"""
Setup script for seestar-tbl-average package
"""

from setuptools import setup, find_packages
import os

# Read the contents of your README file
this_directory = os.path.abspath(os.path.dirname(__file__))

# Read requirements from requirements.txt
def read_requirements():
    requirements_path = os.path.join(this_directory, 'requirements.txt')
    if os.path.exists(requirements_path):
        with open(requirements_path, 'r', encoding='utf-8') as f:
            requirements = []
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # Remove version constraints for basic setup
                    if '>=' in line:
                        package = line.split('>=')[0]
                        requirements.append(package)
                    else:
                        requirements.append(line)
            return requirements
    return ['pandas', 'numpy']

setup(
    name="seestar-tbl-average",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Batch averaging script for .tbl astronomical data",
    long_description="""
    A Python tool for processing astronomical .tbl files by performing batch averaging
    with outlier removal. Designed for Seestar telescope data processing.
    
    Features:
    - Flexible input file specification
    - Configurable batch size for averaging
    - Outlier detection and removal
    - Timestamp column preservation
    - Command-line interface
    """,
    long_description_content_type="text/plain",
    url="https://github.com/yourusername/seestar-tbl-average",
    packages=find_packages(),
    py_modules=['seestar_tbl_average'],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Astronomy",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    install_requires=read_requirements(),
    entry_points={
        'console_scripts': [
            'seestar-tbl-average=seestar_tbl_average:main_cli',
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
