"""Fullscreen player view on the Pi desktop's HDMI screen."""
from math import ceil
import os
from time import monotonic
import tkinter as tk

from PIL import Image

from radio_screen import render_radio
from screen import fault


def holder_viewport(width, height):
    # The holder opening is 140 x 87 mm. Leave clearance for the print and
    # mounting alignment on the Hosyond's 154.2 x 85.9 mm active area.
    safe_width = width * 880 // 1024
    safe_height = height * 500 // 600
    unit = min(safe_width // 16, safe_height // 9)
    return unit * 16, unit * 9


class Console:
    def __init__(self, stack):
        self.window = tk.Tk(screenName=os.environ.get("DISPLAY") or ":0")
        stack.callback(self.window.destroy)
        self.window.title("Last Transmission")
        self.window.configure(background="black", cursor="none")
        self.window.attributes("-fullscreen", True)
        self.window.protocol("WM_DELETE_WINDOW", self.request_close)
        self.window.bind("<Escape>", self.request_close)
        self.viewport = holder_viewport(self.window.winfo_screenwidth(),
                                        self.window.winfo_screenheight())
        self.scale = ceil(self.viewport[0] / 240)
        self.label = tk.Label(self.window, borderwidth=0, highlightthickness=0)
        self.label.place(relx=0.5, rely=0.5, anchor="center")
        self.photo = None
        self.last_view = None
        self.closed = False

    def request_close(self, _event=None):
        self.closed = True

    def show(self, game, voice_active=False):
        activity = int(monotonic() * 6) % 6 if voice_active else None
        view = (game.stage, game.signal, game.status, game.panel, game.ending,
                game.talking, game.voice_enabled, game.seconds_left, game.decoder_moved, activity)
        if view != self.last_view:
            self.set_image(render_radio(game, activity))
            self.last_view = view
        self.window.update()

    def show_fault(self):
        self.set_image(fault(scale=self.scale))
        self.window.update()

    def set_image(self, image):
        # Tk accepts RGB PPM directly, including on Pi OS without Pillow's ImageTk.
        if image.size != self.viewport:
            image = image.resize(self.viewport, Image.Resampling.LANCZOS)
        width, height = image.size
        header = f"P6\n{width} {height}\n255\n".encode("ascii")
        self.photo = tk.PhotoImage(master=self.window, data=header + image.tobytes(), format="PPM")
        self.label.configure(image=self.photo)
