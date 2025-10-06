@echo off
echo Удаляем предыдущие сборки...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del ColorPicker.spec 2>nul

echo Собираем с иконкой...
pyinstaller --onefile --windowed --icon=icon.ico --name "ColorPicker" color_picker.py

echo Готово! Проверь папку dist\
pause