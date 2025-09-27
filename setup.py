from setuptools import setup, find_packages

setup(
    name="wordgame",
    version="0.1",
    packages=find_packages(),
    install_requires=[
        'PyQt6>=6.5.0',
        'pyttsx3>=2.90',
        'python-dateutil>=2.8.2',
    ],
)