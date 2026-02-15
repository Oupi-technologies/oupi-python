"""OUPI SDK - Python package configuration."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="oupi-sdk",
    version="1.0.0",
    author="OUPI Technologies SAS",
    author_email="dev@oupi.ai",
    description="Official Python SDK for the OUPI AI Platform - Unified access to 40+ AI models",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/oupi-tech/oupi-python",
    project_urls={
        "Documentation": "https://docs.oupi.ai",
        "API Reference": "https://api.oupi.ai/docs",
        "Bug Tracker": "https://github.com/oupi-tech/oupi-python/issues",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[],  # Zero dependencies - uses stdlib only
    extras_require={
        "dev": ["pytest", "pytest-cov", "black", "mypy", "ruff"],
    },
    keywords="oupi ai api llm gpt claude gemini deepseek mistral sdk",
)
