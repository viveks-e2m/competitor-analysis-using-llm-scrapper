"""
Setup file for the competitor analysis agent
"""
from setuptools import setup, find_packages

setup(
    name="competitor-agent",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "langchain",
        "langchain-google-genai",
        "beautifulsoup4",
        "requests",
        "python-dotenv"
    ],
    author="Competitor Analysis Team",
    description="A Langchain agent for competitor analysis",
    python_requires=">=3.8",
)