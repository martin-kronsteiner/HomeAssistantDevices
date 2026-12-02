"""Windows notification-area controller for the Audio Light Sync companion.

Run with: pyw companion/tray.pyw
Only this small controller stays open while the audio analysis is stopped.
"""

import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


if sys.platform == "win32":
    WNDPROC = ctypes.WINFUNCTYPE(
        ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT,
        wintypes.WPARAM, wintypes.LPARAM,
    )

    class WNDCLASSEXW(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.UINT), ("style", wintypes.UINT),
            ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
            ("cbWndExtra", ctypes.c_int), ("hInstance", wintypes.HINSTANCE),
            ("hIcon", wintypes.HICON), ("hCursor", ctypes.c_void_p),
            ("hbrBackground", wintypes.HBRUSH), ("lpszMenuName", wintypes.LPCWSTR),
            ("lpszClassName", wintypes.LPCWSTR), ("hIconSm", wintypes.HICON),
        ]

    class GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", wintypes.DWORD), ("Data2", wintypes.WORD),
            ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8),
        ]

    class NOTIFYICONDATAW(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND),
            ("uID", wintypes.UINT), ("uFlags", wintypes.UINT),
            ("uCallbackMessage", wintypes.UINT), ("hIcon", wintypes.HICON),
            ("szTip", wintypes.WCHAR * 128), ("dwState", wintypes.DWORD),
            ("dwStateMask", wintypes.DWORD), ("szInfo", wintypes.WCHAR * 256),
            ("uVersion", wintypes.UINT), ("szInfoTitle", wintypes.WCHAR * 64),
            ("dwInfoFlags", wintypes.DWORD), ("guidItem", GUID),
            ("hBalloonIcon", wintypes.HICON),
        ]

    class MSG(ctypes.Structure):
        _fields_ = [
            ("hwnd", wintypes.HWND), ("message", wintypes.UINT),
            ("wParam", wintypes.WPARAM), ("lParam", wintypes.LPARAM),
            ("time", wintypes.DWORD), ("pt", wintypes.POINT),
            ("lPrivate", wintypes.DWORD),
        ]


WM_TRAY = 0x8001
WM_TIMER = 0x0113
WM_COMMAND = 0x0111
WM_DESTROY = 0x0002
WM_RBUTTONUP = 0x0205
WM_LBUTTONDBLCLK = 0x0203
ID_START, ID_STOP, ID_AUTOSTART, ID_EXIT, ID_PAIR = 101, 102, 103, 104, 105
NIM_ADD, NIM_MODIFY, NIM_DELETE = 0, 1, 2
NIF_MESSAGE, NIF_ICON, NIF_TIP = 1, 2, 4
MF_STRING, MF_GRAYED, MF_SEPARATOR, MF_CHECKED = 0, 1, 0x800, 8
TPM_RIGHTBUTTON = 2
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "AudioLightSync"


def pythonw_path():
    path = Path(sys.executable)
    if path.name.lower() == "python.exe":
        path = path.with_name("pythonw.exe")
    if path.name.lower() != "pythonw.exe" or not path.is_file():
        raise RuntimeError("Python ohne Konsolenfenster (pythonw.exe) wurde nicht gefunden.")
    return path


def launcher_path():
    return Path(shutil.which("pyw.exe") or pythonw_path())


def startup_command():
    if getattr(sys, "frozen", False):
        return f'"{Path(sys.executable).resolve()}" --start'
    return f'"{launcher_path()}" "{Path(__file__).resolve()}" --start'


def legacy_command():
    if getattr(sys, "frozen", False):
        return None
    return f'"{launcher_path()}" "{Path(__file__).with_name("startup.pyw").resolve()}"'


def autostart_value():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            return winreg.QueryValueEx(key, RUN_NAME)[0]
    except FileNotFoundError:
        return None


def set_autostart(enable):
    import winreg
    current = autostart_value()
    if current and current not in (startup_command(), legacy_command()):
        raise RuntimeError("Ein anderer AudioLightSync-Autostart-Eintrag ist vorhanden.")
    if enable:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                                winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, startup_command())
    elif current:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                            winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, RUN_NAME)


class Tray:
    def __init__(self):
        if sys.platform != "win32":
            raise RuntimeError("The tray requires Windows.")
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.shell32 = ctypes.WinDLL("shell32", use_last_error=True)
        self._configure_apis()
        self.icons = {}
        self.window_proc = WNDPROC(self._window_proc)
        self.hwnd = None
        self.process = None
        self.stop_requested_at = None
        self.start_at = None
        self.close_after_stop = False
        self.last_state = None
        self.exit_error = False
        self.local_dir = Path(os.environ["LOCALAPPDATA"]) / "AudioLightSync"
        self.local_dir.mkdir(parents=True, exist_ok=True)

    def _configure_apis(self):
        u, k, s = self.user32, self.kernel32, self.shell32
        k.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
        k.GetModuleHandleW.restype = wintypes.HMODULE
        k.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
        k.CreateMutexW.restype = wintypes.HANDLE
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        u.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
        u.RegisterClassExW.restype = wintypes.ATOM
        u.CreateWindowExW.argtypes = [
            wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, ctypes.c_void_p,
        ]
        u.CreateWindowExW.restype = wintypes.HWND
        u.DefWindowProcW.argtypes = [
            wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
        ]
        u.DefWindowProcW.restype = ctypes.c_ssize_t
        u.LoadImageW.argtypes = [
            wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT,
            ctypes.c_int, ctypes.c_int, wintypes.UINT,
        ]
        u.LoadImageW.restype = wintypes.HICON
        u.DestroyIcon.argtypes = [wintypes.HICON]
        u.GetSystemMetrics.argtypes = [ctypes.c_int]
        u.GetSystemMetrics.restype = ctypes.c_int
        u.CreatePopupMenu.restype = wintypes.HMENU
        u.AppendMenuW.argtypes = [
            wintypes.HMENU, wintypes.UINT, ctypes.c_size_t, wintypes.LPCWSTR,
        ]
        u.SetMenuDefaultItem.argtypes = [wintypes.HMENU, wintypes.UINT, wintypes.UINT]
        u.SetMenuDefaultItem.restype = wintypes.BOOL
        u.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
        u.TrackPopupMenu.argtypes = [
            wintypes.HMENU, wintypes.UINT, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, wintypes.HWND, ctypes.c_void_p,
        ]
        u.SetTimer.argtypes = [
            wintypes.HWND, ctypes.c_size_t, wintypes.UINT, ctypes.c_void_p,
        ]
        u.MessageBoxW.argtypes = [
            wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT,
        ]
        u.GetMessageW.argtypes = [ctypes.POINTER(MSG), wintypes.HWND,
                                   wintypes.UINT, wintypes.UINT]
        u.GetMessageW.restype = ctypes.c_int
        u.DestroyWindow.argtypes = [wintypes.HWND]
        u.SetForegroundWindow.argtypes = [wintypes.HWND]
        u.DestroyMenu.argtypes = [wintypes.HMENU]
        u.TranslateMessage.argtypes = [ctypes.POINTER(MSG)]
        u.DispatchMessageW.argtypes = [ctypes.POINTER(MSG)]
        u.PostMessageW.argtypes = [
            wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
        ]
        s.Shell_NotifyIconW.argtypes = [
            wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATAW),
        ]
        s.Shell_NotifyIconW.restype = wintypes.BOOL

    def _load_icons(self):
        size = (self.user32.GetSystemMetrics(49),
                self.user32.GetSystemMetrics(50))  # SM_CXSMICON / SM_CYSMICON
        icons = {}
        try:
            for state in ("stopped", "waiting", "active", "offline", "error"):
                path = Path(__file__).with_name("icons") / (state + ".ico")
                handle = self.user32.LoadImageW(
                    None, str(path), 1, size[0], size[1], 0x10)  # IMAGE_ICON, LR_LOADFROMFILE
                if not handle:
                    raise OSError(ctypes.get_last_error(), f"Cannot load icon: {path}")
                icons[state] = handle
        except Exception:
            for handle in icons.values():
                self.user32.DestroyIcon(handle)
            raise
        return icons

    def _notify_data(self, state):
        icon = self.icons.get(state, self.icons["waiting"])
        data = NOTIFYICONDATAW()
        data.cbSize = ctypes.sizeof(data)
        data.hWnd = self.hwnd
        data.uID = 1
        data.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        data.uCallbackMessage = WM_TRAY
        data.hIcon = icon
        data.szTip = ("Audio Light Sync: " + self._label(state))[:127]
        return data

    @staticmethod
    def _label(state):
        return {
            "stopped": "Gestoppt", "starting": "Startet",
            "waiting": "Wartet auf HA-Schalter", "active": "Musik aktiv",
            "offline": "HA nicht erreichbar", "stopping": "Stoppt",
            "error": "Fehler – Protokoll prüfen",
        }[state]

    def _state(self):
        if self.process is None:
            if self.start_at is not None:
                return "starting"
            return "error" if self.exit_error else "stopped"
        if self.stop_requested_at is not None:
            return "stopping"
        try:
            status = json.loads((self.local_dir / "status.json").read_text(
                encoding="utf-8"))
            if status.get("pid") == self.process.pid and status.get("state") in (
                    "starting", "waiting", "active", "offline"):
                return status["state"]
        except (OSError, ValueError):
            pass
        return "starting"

    def _refresh(self):
        if self.start_at is not None and time.monotonic() >= self.start_at:
            self.start_at = None
            self._start()
        if self.process and self.process.poll() is not None:
            failed = self.stop_requested_at is None
            self.process = None
            self.stop_requested_at = None
            self.exit_error = self.exit_error or failed
            if self.close_after_stop:
                self.user32.DestroyWindow(self.hwnd)
                return
        if self.process and self.stop_requested_at is not None:
            if time.monotonic() - self.stop_requested_at > 10:
                # The worker first has time to send REST to HA.
                self.process.terminate()
                self.stop_requested_at = time.monotonic()
                self.exit_error = True
        state = self._state()
        if state != self.last_state:
            self.last_state = state
            data = self._notify_data(state)
            self.shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(data))

    def _start(self):
        self.start_at = None
        if self.process:
            return
        if not (self.local_dir / "pairing.json").is_file():
            if getattr(sys, "frozen", False):
                self._pair()
            else:
                self._error("Kopplung fehlt. Zuerst einmal 'py companion/live.py --pair' ausführen.")
            return
        frozen = getattr(sys, "frozen", False)
        runner = Path(sys.executable).resolve() if frozen else Path(__file__).with_name("startup.pyw")
        command = [str(runner), "--worker"] if frozen else [str(pythonw_path()), str(runner)]
        try:
            self.process = subprocess.Popen(
                command, cwd=str(runner.parent),
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except OSError as exc:
            self._error(str(exc))
            return
        self.last_state = None
        self.exit_error = False
        self._refresh()

    def _pair(self):
        if not getattr(sys, "frozen", False):
            self._error("Zum Koppeln 'py companion/live.py --pair' ausführen.")
            return
        try:
            subprocess.Popen([str(Path(sys.executable).resolve()), "--pair"],
                             creationflags=subprocess.CREATE_NO_WINDOW)
        except OSError as exc:
            self._error(str(exc))

    def _stop(self):
        self.start_at = None
        if self.process is None or self.stop_requested_at is not None:
            self._refresh()
            return
        try:
            self.process.stdin.write(b"stop\n")
            self.process.stdin.flush()
            self.process.stdin.close()
        except OSError:
            pass
        self.stop_requested_at = time.monotonic()
        self._refresh()

    def _error(self, message):
        self.user32.MessageBoxW(self.hwnd, message, "Audio Light Sync", 0x10)

    def _show_menu(self):
        menu = self.user32.CreatePopupMenu()
        state = self._state()
        self.user32.AppendMenuW(menu, MF_STRING, 0, "Audio Light Sync")
        # Windows renders the default menu item in bold. Its command ID 0
        # is deliberately ignored, so the title is visible but has no action.
        self.user32.SetMenuDefaultItem(menu, 0, 1)  # first item by position
        self.user32.AppendMenuW(menu, MF_STRING | MF_GRAYED, 0,
                                "Status: " + self._label(state))
        self.user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        self.user32.AppendMenuW(
            menu, MF_STRING | (MF_GRAYED if self.process or self.start_at else 0),
            ID_START, "Starten")
        self.user32.AppendMenuW(
            menu, MF_STRING | (MF_GRAYED if not self.process and not self.start_at else 0),
            ID_STOP, "Stoppen")
        self.user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        if getattr(sys, "frozen", False):
            self.user32.AppendMenuW(menu, MF_STRING, ID_PAIR, "PC koppeln …")
            self.user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        try:
            checked = autostart_value() == startup_command()
        except OSError:
            checked = False
        self.user32.AppendMenuW(
            menu, MF_STRING | (MF_CHECKED if checked else 0),
            ID_AUTOSTART, "Mit Windows starten")
        self.user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        self.user32.AppendMenuW(menu, MF_STRING, ID_EXIT, "Beenden")
        position = wintypes.POINT()
        self.user32.GetCursorPos(ctypes.byref(position))
        self.user32.SetForegroundWindow(self.hwnd)
        self.user32.TrackPopupMenu(
            menu, TPM_RIGHTBUTTON, position.x, position.y, 0, self.hwnd, None)
        self.user32.DestroyMenu(menu)
        # Required so a dismissed notification-area menu closes normally.
        self.user32.PostMessageW(self.hwnd, 0, 0, 0)

    def _window_proc(self, hwnd, message, wparam, lparam):
        if message == WM_TRAY:
            if lparam in (WM_RBUTTONUP, WM_LBUTTONDBLCLK):
                self._show_menu()
            return 0
        if message == WM_TIMER:
            self._refresh()
            return 0
        if message == WM_COMMAND:
            command = wparam & 0xFFFF
            if command == ID_START:
                self._start()
            elif command == ID_STOP:
                self._stop()
            elif command == ID_AUTOSTART:
                try:
                    set_autostart(autostart_value() != startup_command())
                except (OSError, RuntimeError) as exc:
                    self._error(str(exc))
            elif command == ID_PAIR:
                self._pair()
            elif command == ID_EXIT:
                self.close_after_stop = True
                if self.process:
                    self._stop()
                else:
                    self.user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY:
            data = self._notify_data("stopped")
            self.shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(data))
            self.user32.PostQuitMessage(0)
            return 0
        return self.user32.DefWindowProcW(hwnd, message, wparam, lparam)

    def run(self):
        mutex = self.kernel32.CreateMutexW(None, False, "Local\\AudioLightSyncTray")
        if not mutex:
            raise OSError(ctypes.get_last_error(), "Cannot create tray mutex")
        if ctypes.get_last_error() == 183:
            self.kernel32.CloseHandle(mutex)
            return
        try:
            self.icons = self._load_icons()
            instance = self.kernel32.GetModuleHandleW(None)
            window_class = WNDCLASSEXW()
            window_class.cbSize = ctypes.sizeof(window_class)
            window_class.lpfnWndProc = self.window_proc
            window_class.hInstance = instance
            window_class.lpszClassName = "AudioLightSyncTrayWindow"
            if not self.user32.RegisterClassExW(ctypes.byref(window_class)):
                raise OSError(ctypes.get_last_error(), "Cannot register tray window")
            self.hwnd = self.user32.CreateWindowExW(
                0, window_class.lpszClassName, "Audio Light Sync",
                0, 0, 0, 0, 0, None, None, instance, None)
            if not self.hwnd:
                raise OSError(ctypes.get_last_error(), "Cannot create tray window")
            data = self._notify_data("stopped")
            if not self.shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(data)):
                raise OSError(ctypes.get_last_error(), "Cannot show notification icon")
            self.last_state = "stopped"
            self.user32.SetTimer(self.hwnd, 1, 500, None)
            if "--start" in sys.argv[1:]:
                # The desktop audio device may appear shortly after sign-in.
                self.start_at = time.monotonic() + 10
                self._refresh()
            message = MSG()
            while self.user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
                self.user32.TranslateMessage(ctypes.byref(message))
                self.user32.DispatchMessageW(ctypes.byref(message))
        finally:
            for handle in self.icons.values():
                self.user32.DestroyIcon(handle)
            self.kernel32.CloseHandle(mutex)


if __name__ == "__main__":
    Tray().run()
