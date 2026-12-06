"""Render the player-facing view for the landscape Mini PiTFT."""
from functools import lru_cache
from math import sin, tau

from PIL import Image, ImageDraw, ImageFont

from game import DISPATCHES, ENDINGS, RECORDS, TARGETS, Stage

BG = "#091820"
WHITE = "#f1f5f5"
MINT = "#6de6be"
AMBER = "#ffd18a"


@lru_cache
def font(size):
    return ImageFont.truetype("DejaVuSans.ttf", size)


def dispatch_symbol(draw, name, x, y):
    if name == "Triangle":
        draw.polygon([(x, y - 8), (x + 9, y + 7), (x - 9, y + 7)],
                     outline=MINT, width=2)
    elif name == "Cross":
        draw.line((x - 8, y, x + 8, y), fill=MINT, width=3)
        draw.line((x, y - 8, x, y + 8), fill=MINT, width=3)
    elif name == "Hexagon":
        draw.polygon([(x - 9, y), (x - 5, y - 8), (x + 5, y - 8), (x + 9, y),
                      (x + 5, y + 8), (x - 5, y + 8)], outline=MINT, width=2)
    elif name == "Moon":
        draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=MINT)
        draw.ellipse((x - 2, y - 10, x + 11, y + 3), fill=BG)


def render(game):
    image = Image.new("RGB", (240, 135), BG)
    draw = ImageDraw.Draw(image)

    def line(y, value, size=13, color=WHITE):
        draw.text((8, y), value, font=font(size), fill=color)

    stage = game.stage
    if stage == Stage.PATCH and game.clue in DISPATCHES:
        letter, sources = DISPATCHES[game.clue]
        line(6, f"ENCRYPTED DISPATCH {letter}", 14, MINT)
        for row, (source, symbols) in enumerate(sources):
            center_y = 42 + 28 * row
            line(center_y - 9, source, 14)
            for index, symbol in enumerate(symbols):
                dispatch_symbol(draw, symbol, 100 + 47 * index, center_y)
            if len(symbols) == 2:
                draw.text((119, center_y - 8), "+", font=font(12), fill=WHITE)
        line(93, "Screen buttons: browse", 11)
    elif game.clue is not None:
        line(6, f"DIAGNOSTIC RECORD {'AB'[game.clue]}", 14, MINT)
        for i, text in enumerate(RECORDS[game.clue]):
            line(36 + 20 * i, text)
        if stage == Stage.RECORD:
            line(76, "1 of 2 checks received", 11, MINT)
            line(95, "Acquiring next signal...", 12)
        else:
            if stage == Stage.DECODER:
                line(82, "RECEIVE ONLY / MIC OFF", 11, AMBER)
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
    elif stage == Stage.BRIEFING:
        line(6, "EMERGENCY LINE", 15, MINT)
        line(27, "Vale gave the field team's names", 12)
        line(43, "to a rival spy service.", 12)
        line(64, "Warn Director Ellis before the", 12)
        line(80, "team walks into a trap.", 12)
        line(106, "Receiver opening after briefing", 11, MINT)
    elif stage == Stage.SIGNAL:
        line(3, f"RECEIVER  /  SIGNAL {game.signal + 1} OF 2", 13, MINT)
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
        line(112, game.status or "Match waves, then release the stick.", 11)
        return image
    elif stage == Stage.DECODER:
        line(6, "DECODER CHECKS  /  2 OF 2", 14, MINT)
        for y, record in zip((25, 54), RECORDS):
            for row, text in enumerate(record):
                line(y + 14 * row, text, 12)
        line(85, "RECEIVE ONLY / MIC OFF", 11, AMBER)
        line(101, "Use both. Press dial to confirm.", 12, MINT)
    elif stage == Stage.PATCH:
        line(6, "PATCH THE TRANSMITTER", 14, MINT)
        count = sum(bool(peers) for peers in game.panel[:4])
        line(40, f"Channels connected {count}/4", 12)
        line(72, "Green button: transmit", 13, MINT)
        line(94, "Screen buttons: browse", 12)
    elif stage == Stage.TALK:
        line(6, "DIRECTOR ELLIS  /  SECURE", 14, MINT)
        line(29, '"Go ahead with your report."', 12)
        if game.voice_enabled:
            line(50, "MIC OPEN  /  RELEASE TO SEND" if game.talking else
                 "Hold green and say one command.", 11, MINT)
        line(73, "Top: Cancel the mission", 12)
        line(91, "Bottom: Proceed with the mission", 12)
    elif stage == Stage.COMPLETE:
        title, *message = ENDINGS[game.ending]
        line(6, title, 14, MINT if game.ending == "cancel" else AMBER)
        for i, text in enumerate(message):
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
