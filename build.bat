@echo off
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --icon=icons8-spreadsheet-48.ico --name="РасписаниеЗанятий" main.py
pause