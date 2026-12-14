"""Raccourcis clavier globaux (Windows) : ils marchent même quand Dofus a le focus.

Une page web ne reçoit les touches que lorsqu'elle est au premier plan ; le serveur local, lui,
peut demander à Windows (RegisterHotKey) d'être prévenu d'une touche partout. Chaque appui est
transmis à la page par un flux d'événements (GET /events).

Attention : une touche enregistrée ainsi n'arrive plus au jeu. Choisir des touches que Dofus
n'utilise pas (F7, F8, Pause, une combinaison Ctrl+Alt+…).
"""

import queue
import sys
import threading

MODS = {"ctrl": 0x0002, "alt": 0x0001, "shift": 0x0004, "win": 0x0008}
MOD_NOREPEAT = 0x4000
WM_HOTKEY, WM_APP = 0x0312, 0x8000

# KeyboardEvent.code (navigateur) -> code de touche virtuelle Windows
VK = {f"F{i}": 0x6F + i for i in range(1, 25)}
VK.update({f"Key{c}": ord(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"})
VK.update({f"Digit{d}": ord(str(d)) for d in range(10)})
VK.update({f"Numpad{d}": 0x60 + d for d in range(10)})
VK.update({"Pause": 0x13, "ScrollLock": 0x91, "Insert": 0x2D, "Delete": 0x2E, "Home": 0x24,
           "End": 0x23, "PageUp": 0x21, "PageDown": 0x22, "Space": 0x20, "Enter": 0x0D,
           "Backspace": 0x08, "Tab": 0x09, "Escape": 0x1B, "ArrowLeft": 0x25, "ArrowUp": 0x26,
           "ArrowRight": 0x27, "ArrowDown": 0x28, "NumpadAdd": 0x6B, "NumpadSubtract": 0x6D,
           "NumpadMultiply": 0x6A, "NumpadDivide": 0x6F, "NumpadDecimal": 0x6E,
           "Backquote": 0xC0, "Minus": 0xBD, "Equal": 0xBB, "BracketLeft": 0xDB,
           "BracketRight": 0xDD, "Backslash": 0xDC, "Semicolon": 0xBA, "Quote": 0xDE,
           "Comma": 0xBC, "Period": 0xBE, "Slash": 0xBF, "IntlBackslash": 0xE2})
ACTIONS = ("skip", "clear")


def parse(combo: str):
    """« ctrl+alt+F8 » -> (modificateurs, touche virtuelle) ; ValueError si inconnu."""
    parts = [p.strip() for p in combo.split("+") if p.strip()]
    if not parts or parts[-1] not in VK:
        raise ValueError(combo)
    mods = 0
    for p in parts[:-1]:
        if p.lower() not in MODS:
            raise ValueError(combo)
        mods |= MODS[p.lower()]
    return mods, VK[parts[-1]]


class Hotkeys:
    def __init__(self):
        self.supported = sys.platform == "win32"
        self.bindings = {}            # action -> combinaison active
        self.errors = {}              # action -> raison de l'échec
        self.listeners = set()
        self.lock = threading.Lock()
        self._pending = None
        self._done = threading.Event()
        self._thread_id = None
        if self.supported:
            ready = threading.Event()
            threading.Thread(target=self._loop, args=(ready,), daemon=True).start()
            ready.wait(5)

    # --- côté page ---
    def subscribe(self):
        q = queue.Queue()
        with self.lock:
            self.listeners.add(q)
        return q

    def unsubscribe(self, q):
        with self.lock:
            self.listeners.discard(q)
        # Page fermée : on rend les touches au jeu si aucune page ne revient dans les 5 s.
        def release():
            with self.lock:
                idle = not self.listeners
            if idle and self.bindings:
                self.set_bindings({})
                print("Plus aucune page ouverte : raccourcis globaux libérés.")
        threading.Timer(5, release).start()

    def emit(self, action):
        with self.lock:
            for q in self.listeners:
                q.put(action)

    def set_bindings(self, wanted: dict):
        """Remplace les raccourcis ; renvoie (actifs, erreurs)."""
        clean = {a: str(wanted.get(a) or "") for a in ACTIONS}
        if not self.supported:
            return {}, {a: "raccourcis globaux disponibles sous Windows seulement" for a in clean if clean[a]}
        import ctypes
        self._pending = clean
        self._done.clear()
        ctypes.windll.user32.PostThreadMessageW(self._thread_id, WM_APP, 0, 0)
        self._done.wait(5)
        return dict(self.bindings), dict(self.errors)

    # --- fil Windows : les raccourcis appartiennent au fil qui les enregistre ---
    def _loop(self, ready):
        import ctypes
        from ctypes import wintypes
        user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
        self._thread_id = kernel32.GetCurrentThreadId()
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)  # crée la file de messages
        ready.set()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY and 1 <= msg.wParam <= len(ACTIONS):
                self.emit(ACTIONS[msg.wParam - 1])
            elif msg.message == WM_APP and self._pending is not None:
                for i in range(len(ACTIONS)):
                    user32.UnregisterHotKey(None, i + 1)
                self.bindings, self.errors = {}, {}
                for i, action in enumerate(ACTIONS):
                    combo = self._pending.get(action)
                    if not combo:
                        continue
                    try:
                        mods, vk = parse(combo)
                    except ValueError:
                        self.errors[action] = "touche non prise en charge"
                        continue
                    if user32.RegisterHotKey(None, i + 1, mods | MOD_NOREPEAT, vk):
                        self.bindings[action] = combo
                    else:
                        self.errors[action] = "touche déjà prise par un autre programme"
                self._pending = None
                self._done.set()
