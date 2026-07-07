# Widgets

Windows desktop widgets and helpers built with Python and PySide6.

This repo includes:

- `main.py`: a control panel for managing the widgets
- `Battery_widget.py`: animated battery display
- `timewidget.py`: transparent clock widget
- `SearchWidget.py`: desktop search bar widget
- `AutoAppOpener.py`: hotkey-based app launcher that can pin apps on top

## Features

- Toggle individual widgets from a controller window
- Move widgets around and save their positions
- Reset widget layout to default positions
- Show battery status, time, and a desktop search bar
- Launch common apps with keyboard shortcuts

## Requirements

- Python 3.10+
- Windows
- `PySide6`
- `psutil`
- `keyboard`

## Install

```bash
pip install PySide6 psutil keyboard
```

## Run

Launch the widget controller:

```bash
python main.py
```

Launch the app opener helper:

```bash
python AutoAppOpener.py
```

## Shortcuts

In `main.py`:

- `Ctrl+Shift+W` toggles the controller window

In `AutoAppOpener.py`:

- `Alt+A` opens Chrome
- `Alt+N` opens Notepad
- `Alt+B` opens Microsoft Word
- `Alt+Shift+Esc` keeps the hotkey script running

## Notes

- Widget positions are saved in `widget_positions.json`.
- The project is designed for Windows desktop usage.
- Some window pinning behavior may depend on elevated permissions or other always-on-top tools.

