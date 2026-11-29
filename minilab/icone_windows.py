"""Sous Windows, donne à la fenêtre l'icône nette du fichier .ico (au lieu de celle du navigateur)."""
import os
import time

from .maj import CODE


def apply():
    if os.name != "nt":
        return
    try:
        import ctypes
        from ctypes import wintypes
        user = ctypes.WinDLL("user32")
        user.LoadImageW.restype = wintypes.HANDLE
        user.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT, ctypes.c_int,
                                    ctypes.c_int, wintypes.UINT]
        user.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.HANDLE,
                                             wintypes.UINT, wintypes.UINT, ctypes.c_void_p]
        callback = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        path = os.path.join(CODE, "ui", "icone.ico")
        # (ICON_SMALL, SM_CXSMICON), (ICON_BIG, SM_CXICON) ; image chargée au double pour la barre des tâches
        icons = [(kind, user.LoadImageW(None, path, 1, size, size, 0x10))
                 for kind, size in ((0, user.GetSystemMetrics(49)), (1, user.GetSystemMetrics(11) * 2))]

        def visit(window, _):
            title, name = ctypes.create_unicode_buffer(80), ctypes.create_unicode_buffer(80)
            user.GetWindowTextW(window, title, 80)
            user.GetClassNameW(window, name, 80)
            if title.value == "MiniLab" and name.value.startswith("Chrome_WidgetWin"):
                for kind, icon in icons:
                    if icon:
                        user.SendMessageTimeoutW(window, 0x80, kind, icon, 2, 500, None)
            return True

        for delay in (0.5, 3):                  # le navigateur peut remettre son icône juste après l'ouverture
            time.sleep(delay)
            user.EnumWindows(callback(visit), 0)
    except Exception:
        pass                                    # simple confort : jamais bloquant
