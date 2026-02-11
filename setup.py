from setuptools import setup, find_packages

setup(
    name="databricks-azure-ai-integration",
    version="1.0.0",
    description="Production-ready integration of Databricks with Azure AI Foundry",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/databricks-azure-ai-foundry-integration",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "azure-ai-projects>=0.15.0",
        "azure-identity>=1.14.0",
        "databricks-sdk>=0.28.0",
        "python-dotenv>=1.0.0",
        "requests>=2.31.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ]
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)