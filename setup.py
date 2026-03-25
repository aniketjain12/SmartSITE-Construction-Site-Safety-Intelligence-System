"""
Setup file for SmartSITE package
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="smartsite",
    version="1.0.0",
    author="SmartSITE Team",
    description="AI-Powered Construction Site Safety Intelligence System",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "opencv-python>=4.8.0",
        "torch>=2.1.0",
        "torchvision>=0.16.0",
        "ultralytics>=8.0.0",
        "numpy>=1.24.0",
        "pandas>=2.1.0",
        "pyyaml>=6.0",
        "flask>=3.0.0",
        "flask-cors>=4.0.0",
        "pillow>=10.0.0",
        "scikit-image>=0.22.0",
        "scipy>=1.11.0",
        "requests>=2.31.0",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    keywords="object-detection safety construction computer-vision yolo",
    project_urls={
        "Bug Reports": "https://github.com/smartsite/issues",
        "Documentation": "https://github.com/smartsite/docs",
        "Source Code": "https://github.com/smartsite/",
    },
)
