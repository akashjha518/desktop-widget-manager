import keyboard
import ctypes
import subprocess
import time


user32 = ctypes.windll.user32


def launch_app(path):
    process = subprocess.Popen([path])
    return process.pid


def find_window(pid=None, title_contains=None, class_name=None):
    found_hwnd = None

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def enum_windows_proc(hwnd, lparam):
        nonlocal found_hwnd
        if not user32.IsWindowVisible(hwnd):
            return True

        class_buffer = ctypes.create_unicode_buffer(256)
        title_buffer = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, class_buffer, len(class_buffer))
        user32.GetWindowTextW(hwnd, title_buffer, len(title_buffer))

        current_class = class_buffer.value
        current_title = title_buffer.value
        window_pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(window_pid))

        pid_matches = not pid or window_pid.value == pid
        class_matches = not class_name or current_class == class_name
        title_matches = not title_contains or title_contains.lower() in current_title.lower()
        if pid_matches and class_matches and title_matches:
            found_hwnd = hwnd
            return False
        return True

    user32.EnumWindows(enum_windows_proc, 0)
    return found_hwnd


def pin_window_to_top(pid=None, title_contains=None, class_name=None, timeout=10):
    hwnd = None
    deadline = time.time() + timeout
    while time.time() < deadline:
        hwnd = find_window(pid=pid, title_contains=title_contains, class_name=class_name)
        if hwnd:
            break
        time.sleep(0.1)

    if not hwnd:
        raise OSError("Could not find target window to pin on top")

    SWP_NOMOVE = 0x0002
    SWP_NOSIZE = 0x0001
    HWND_TOPMOST = -1
    user32.SetWindowPos(
        hwnd,
        HWND_TOPMOST,
        0,
        0,
        0,
        0,
        SWP_NOMOVE | SWP_NOSIZE,
    )
    user32.ShowWindow(hwnd, 5)
    user32.SetForegroundWindow(hwnd)


def open_and_pin(path, title_contains=None, class_name=None):
    pid = launch_app(path)
    pin_window_to_top(pid=pid, title_contains=title_contains, class_name=class_name)


def is_running_as_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except OSError:
        return False

# Function to open Chrome
def open_chrome():
    open_and_pin(
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        class_name="Chrome_WidgetWin_1",
    )

# Function to open Notepad
def open_notepad():
    open_and_pin(r"notepad.exe", class_name="Notepad")

# Function to open Microsoft Word
def open_word():
    open_and_pin(
        r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
        class_name="OpusApp",
    )

# Assign hotkeys
keyboard.add_hotkey("alt+a", open_chrome)   # Press alt+a to open Chrome
keyboard.add_hotkey("alt+n", open_notepad) # Press alt+n to open Notepad
keyboard.add_hotkey("alt+b", open_word)    # Press alt+b to open Microsoft Word

if is_running_as_admin():
    print("Warning: AutoAppOpener.py is running as administrator. PowerToys Always on Top may not work on launched apps unless PowerToys is also elevated.")

keyboard.wait("alt+shift+esc")  # Keeps the script running in the background
