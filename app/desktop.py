"""Small Windows integration; no system settings are changed until the user opts in."""
import os
import subprocess
import sys
from pathlib import Path

IS_WINDOWS = os.name == 'nt'
RUN_KEY = r'Software\Microsoft\Windows\CurrentVersion\Run'
RUN_NAME = 'WombatKingDesktop'
if IS_WINDOWS:
    import ctypes as c
    from ctypes import wintypes as w
    import winreg
    user = c.WinDLL('user32', use_last_error=True)
    def api(name, out, *args):
        fn = getattr(user, name)
        fn.restype, fn.argtypes = out, args
        return fn
    ancestor = api('GetAncestor', w.HWND, w.HWND, w.UINT)
    get_style = api('GetWindowLongPtrW' if c.sizeof(c.c_void_p) == 8 else 'GetWindowLongW',
                    c.c_ssize_t, w.HWND, c.c_int)
    set_style = api('SetWindowLongPtrW' if c.sizeof(c.c_void_p) == 8 else 'SetWindowLongW',
                    c.c_ssize_t, w.HWND, c.c_int, c.c_ssize_t)
    set_pos = api('SetWindowPos', w.BOOL, w.HWND, w.HWND, c.c_int, c.c_int, c.c_int, c.c_int, w.UINT)
    fg_window = api('GetForegroundWindow', w.HWND)
    bring_foreground = api('SetForegroundWindow', w.BOOL, w.HWND)
    get_rect = api('GetWindowRect', w.BOOL, w.HWND, c.POINTER(w.RECT))
    spi = api('SystemParametersInfoW', w.BOOL, w.UINT, w.UINT, c.c_void_p, w.UINT)
    get_monitor = api('MonitorFromWindow', w.HANDLE, w.HWND, w.DWORD)
    class MonitorInfo(c.Structure):
        _fields_ = [('size', w.DWORD), ('screen', w.RECT), ('work', w.RECT), ('flags', w.DWORD)]
    get_monitor_info = api('GetMonitorInfoW', w.BOOL, w.HANDLE, c.POINTER(MonitorInfo))
    foreground_class = api('GetClassNameW', c.c_int, w.HWND, w.LPWSTR, c.c_int)
    zoomed = api('IsZoomed', w.BOOL, w.HWND)
    multimedia = c.WinDLL('winmm')

def frame_timer(active):
    """Request finer Tk timer granularity only during short reactions."""
    if IS_WINDOWS:
        if active:
            multimedia.timeBeginPeriod(1)
        else:
            multimedia.timeEndPeriod(1)

def work_area(root):
    if IS_WINDOWS:
        r = w.RECT()
        if spi(0x0030, 0, c.byref(r), 0):
            return r.left, r.top, r.right, r.bottom
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()

def handle(root):
    inner = root.winfo_id()
    return ancestor(inner, 2) or inner

def set_passive(root, passive):
    if IS_WINDOWS:
        hwnd = handle(root)
        current = get_style(hwnd, -20)
        mask = 0x08000000  # WS_EX_NOACTIVATE
        updated = (current | mask) if passive else (current & ~mask)
        if updated != current:
            set_style(hwnd, -20, updated)
            set_pos(hwnd, None, 0, 0, 0, 0, 0x37)  # no move, resize, z-order or activation

def activate(root):
    if IS_WINDOWS:
        bring_foreground(handle(root))

def fullscreen_in_front(root):
    if not IS_WINDOWS:
        return False
    front = fg_window()
    if not front or front == handle(root):
        return False
    name = c.create_unicode_buffer(96)
    foreground_class(front, name, len(name))
    if name.value in ('Progman', 'WorkerW', 'Shell_TrayWnd', 'Shell_SecondaryTrayWnd'):
        return False
    if zoomed(front) and get_style(front, -16) & 0x00C00000:
        return False  # ordinary maximized app
    monitor = get_monitor(front, 2)
    info = MonitorInfo()
    info.size = c.sizeof(info)
    win = w.RECT()
    if not monitor or not get_monitor_info(monitor, c.byref(info)) or not get_rect(front, c.byref(win)):
        return False
    screen = info.screen
    wx, wy, wr, wb = work_area(root)
    if screen.right <= wx or screen.left >= wr or screen.bottom <= wy or screen.top >= wb:
        return False
    return (win.left <= screen.left + 2 and win.top <= screen.top + 2 and
            win.right >= screen.right - 2 and win.bottom >= screen.bottom - 2)

def startup_command(script):
    python = Path(sys.executable)
    if getattr(sys, 'frozen', False):
        return subprocess.list2cmdline([str(python.resolve())])
    silent = python.with_name('pythonw.exe')
    if silent.is_file():
        python = silent
    return subprocess.list2cmdline([str(python.resolve()), str(script.resolve())])

def startup_enabled():
    if not IS_WINDOWS:
        return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            return bool(winreg.QueryValueEx(key, RUN_NAME)[0])
    except FileNotFoundError:
        return False

def set_startup(enabled, script):
    if not IS_WINDOWS:
        raise OSError('开机自启只支持 Windows。')
    if enabled:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, startup_command(script))
    else:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, RUN_NAME)
        except FileNotFoundError:
            pass
