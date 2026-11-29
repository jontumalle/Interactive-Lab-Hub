"""Render the player-facing view for the landscape Mini PiTFT."""
from functools import lru_cache
from math import sin, tau

from PIL import Image, ImageDraw, ImageFont

from game import FINAL_MESSAGE, RECORDS, TARGETS, Stage

BG = "#091820"
WHITE = "#f1f5f5"
MINT = "#6de6be"
AMBER = "#ffd18a"


@lru_cache
def font(size):
    return ImageFont.truetype("DejaVuSans.ttf", size)


def render(game):
    image = Image.new("RGB", (240, 135), BG)
    draw = ImageDraw.Draw(image)

    def line(y, value, size=13, color=WHITE):
        draw.text((8, y), value, font=font(size), fill=color)

    stage = game.stage
    if game.clue is not None:
        line(6, f"DIAGNOSTIC RECORD {'AB'[game.clue]}", 14, MINT)
        for i, text in enumerate(RECORDS[game.clue]):
            line(36 + 20 * i, text)
        if stage == Stage.RECORD:
            line(95, "Right button: next signal", 12)
        else:
            if stage == Stage.DECODER:
                line(82, "Use both records. Press the dial.", 12)
            line(100, "Screen buttons: browse", 12)
    elif stage == Stage.HOME:
        line(6, "SETUP  /  WHEEL HOME", 14, MINT)
        line(35, "Align Triangle to 1.")
        line(55, "Press the dial.")
        line(82, "Patch leads can stay in place.", 12)
    elif stage == Stage.CALIBRATE:
        line(6, "SETUP  /  CALIBRATE", 14, MINT)
        line(35, "Turn exactly once clockwise.")
        line(55, "Stop with Triangle at 1.")
        line(75, "Press the dial.")
    elif stage == Stage.SIGNAL:
        line(3, f"SIGNAL {game.signal + 1} OF 2", 14, MINT)
        line(23, "Target", 11, MINT)
        draw.line((64, 32, 79, 32), fill=WHITE)
        draw.line((84, 32, 99, 32), fill=WHITE)
        draw.text((104, 23), "Signal", font=font(11), fill=WHITE)
        draw.line((8, 74, 231, 74), fill="#304451")
        for (cycles, amplitude), dashed in ((TARGETS[game.signal], False),
                                             ((game.frequency, game.amplitude), True)):
            points = [(8 + x, 74 - amplitude * 38 * sin(tau * cycles * x / 223))
                      for x in range(224)]
            if dashed:
                for start in range(0, len(points), 10):
                    draw.line(points[start:start + 6], fill=WHITE)
            else:
                draw.line(points, fill=MINT, width=2)
        line(112, game.status or "Match both waves, then release.", 11)
        return image
    elif stage == Stage.DECODER:
        line(6, "SET THE DECODER", 14, MINT)
        line(37, "Use both diagnostic records.")
        line(57, "Turn to align. Press the dial.")
        line(89, "Screen buttons: browse", 12)
    elif stage == Stage.PATCH:
        line(6, "PATCH THE TRANSMITTER", 14, MINT)
        count = sum(bool(peers) for peers in game.panel[:4])
        line(31, "Collect both dispatch cards.")
        line(52, f"Decode and route sources ({count}/4).", 12)
        line(72, "Green button: transmit", 13, MINT)
        line(94, "Screen buttons: browse", 12)
    else:
        line(6, "TRANSMISSION RECEIVED", 14, MINT)
        for i, text in enumerate(FINAL_MESSAGE):
            line(38 + 19 * i, text)
        line(95, "Hold both screen buttons to reset.", 11)
    if game.status and game.status != "Dispatch unlocked":
        line(119, game.status, 11, AMBER)
    return image


def fault():
    image = Image.new("RGB", (240, 135), BG)
    draw = ImageDraw.Draw(image)
    draw.text((8, 10), "HARDWARE ERROR", font=font(15), fill=AMBER)
    draw.text((8, 43), "See the Pi terminal for details.", font=font(12), fill=WHITE)
    draw.text((8, 66), "Restart after fixing the issue.", font=font(12), fill=WHITE)
    return image
