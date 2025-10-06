# build.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
import PyInstaller.__main__
import os

PyInstaller.__main__.run([
    'color_picker.py',
    '--onefile',
    '--windowed',
    '--name=ColorPicker',
    '--icon=icon.ico',
    '--clean',
    '--noconfirm'
])