"""Render the player-facing views for the receiver and HDMI screen."""
from functools import lru_cache
from math import sin, tau

from PIL import Image, ImageDraw, ImageFont

from game import (CONFIRMED_SETTING, DISPATCHES, ENDINGS, RECORDS, RESTART_PROMPT,
                  START_PROMPT, TARGETS, Stage)

BG = "#091820"
WHITE = "#f1f5f5"
MINT = "#6de6be"
AMBER = "#ffd18a"


@lru_cache
def font(size):
    return ImageFont.truetype("DejaVuSans.ttf", size)


def dispatch_symbol(draw, name, x, y, scale, *, background=BG):
    def point(dx, dy):
        return ((x + dx) * scale, (y + dy) * scale)

    if name == "Triangle":
        draw.polygon([point(0, -8), point(9, 7), point(-9, 7)],
                     outline=MINT, width=2 * scale)
    elif name == "Cross":
        draw.line([point(-8, 0), point(8, 0)], fill=MINT, width=3 * scale)
        draw.line([point(0, -8), point(0, 8)], fill=MINT, width=3 * scale)
    elif name == "Hexagon":
        draw.polygon([point(-9, 0), point(-5, -8), point(5, -8), point(9, 0),
                      point(5, 8), point(-5, 8)], outline=MINT, width=2 * scale)
    elif name == "Moon":
        draw.ellipse([point(-8, -8), point(8, 8)], fill=MINT)
        draw.ellipse([point(-2, -10), point(11, 3)], fill=background)


def render(game, *, scale=1):
    image = Image.new("RGB", (240 * scale, 135 * scale), BG)
    draw = ImageDraw.Draw(image)

    def line(y, value, size=13, color=WHITE, x=8):
        draw.text((x * scale, y * scale), value, font=font(size * scale), fill=color)

    def stroke(points, color, width=1):
        draw.line([(x * scale, y * scale) for x, y in points], fill=color, width=width * scale)

    stage = game.stage
    if stage == Stage.PATCH and game.clue in DISPATCHES:
        letter, sources = DISPATCHES[game.clue]
        line(6, f"ENCRYPTED DISPATCH {letter}", 14, MINT)
        for row, (source, symbols) in enumerate(sources):
            center_y = 42 + 28 * row
            line(center_y - 9, source, 14)
            for index, symbol in enumerate(symbols):
                dispatch_symbol(draw, symbol, 100 + 47 * index, center_y, scale)
            if len(symbols) == 2:
                line(center_y - 8, "+", 12, x=119)
        line(88, "Read each symbol’s wheel number.", 11)
        line(103, "Use the handout to find its trait.", 11)
    elif game.clue is not None:
        line(6, f"DIAGNOSTIC RECORD {'AB'[game.clue]}", 14, MINT)
        for i, text in enumerate(RECORDS[game.clue]):
            line(36 + 20 * i, text)
        if stage == Stage.RECORD:
            line(76, "1 of 2 checks received", 11, MINT)
            line(95, "Acquiring next signal...", 12)
        else:
            line(82, "Screen buttons: browse", 11)
    elif stage == Stage.READY:
        line(6, "LAST TRANSMISSION", 16, MINT)
        line(53, START_PROMPT + ".", 13)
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
        line(3, f"SIGNAL {game.signal + 1} OF 2", 13, MINT)
        line(3, game.clock, 13, AMBER, x=188)
        line(23, "Target", 11, MINT)
        stroke([(64, 32), (79, 32)], WHITE)
        stroke([(84, 32), (99, 32)], WHITE)
        line(23, "Signal", 11, x=104)
        stroke([(8, 74), (231, 74)], "#304451")
        for (cycles, amplitude), dashed in ((TARGETS[game.signal], False),
                                             ((game.frequency, TARGETS[game.signal][1]), True)):
            points = [(8 + x, 74 - amplitude * 38 * sin(tau * cycles * x / 223))
                      for x in range(224)]
            if dashed:
                for start in range(0, len(points), 10):
                    stroke(points[start:start + 6], WHITE)
            else:
                stroke(points, MINT, 2)
        line(112, "Move stick left or right to match.", 12)
        return image
    elif stage == Stage.DECODER:
        line(6, "DECODER CHECKS  /  2 OF 2", 14, MINT)
        for y, record in zip((25, 54), RECORDS):
            for row, text in enumerate(record):
                line(y + 14 * row, text, 12)
        line(85, "Turn wheel to satisfy both checks.", 11, MINT)
        line(101, "Press the dial to confirm.", 12, MINT)
    elif stage == Stage.PATCH:
        line(6, "PATCH THE TRANSMITTER", 14, MINT)
        count = sum(bool(peers) for peers in game.panel[:4])
        line(29, "Star → 5 → Any delay (example)", 12)
        line(46, "Match traits to ports. Use each once.", 11)
        line(63, f"{count}/4 connected · Green to transmit", 11, MINT)
        if game.browse_clues:
            line(83, "Screen buttons: browse", 11)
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
        if game.ending == "timeout":
            line(83, "Press the green Transmit", 13, MINT)
            line(101, "button to reset.", 13, MINT)
        else:
            line(84, (RESTART_PROMPT if game.ending != "cancel" else START_PROMPT) + ".", 11)
        if game.clock:
            line(104, f"Returning to start in {game.clock}", 11, MINT)
    if stage == Stage.PATCH:
        line(103, CONFIRMED_SETTING, 12, AMBER if game.decoder_moved else MINT)
    if game.status:
        line(119, game.status, 11, AMBER)
    return image


def fault(*, scale=1):
    image = Image.new("RGB", (240 * scale, 135 * scale), BG)
    draw = ImageDraw.Draw(image)
    draw.text((8 * scale, 10 * scale), "HARDWARE ERROR", font=font(15 * scale), fill=AMBER)
    draw.text((8 * scale, 43 * scale), "See the Pi terminal for details.",
              font=font(12 * scale), fill=WHITE)
    draw.text((8 * scale, 66 * scale), "Restart after fixing the issue.",
              font=font(12 * scale), fill=WHITE)
    return image


def render_receiver(game, reset_progress=None, reset_complete=False):
    if reset_progress is None and not reset_complete:
        if game.stage in (Stage.HOME, Stage.CALIBRATE, Stage.READY, Stage.SIGNAL, Stage.COMPLETE):
            return render(game)
        image = Image.new("RGB", (240, 135), BG)
        draw = ImageDraw.Draw(image)
        if game.stage == Stage.DECODER:
            draw.text((8, 30), "GO TO THE DECODER WHEEL", font=font(14), fill=MINT)
            draw.text((8, 58), "Follow the checks on the lid screen.", font=font(12), fill=WHITE)
        elif game.stage == Stage.PATCH:
            draw.text((8, 30), "GO TO THE PATCH PANEL", font=font(14), fill=MINT)
            draw.text((8, 58), "Read the dispatches on the lid screen.", font=font(12), fill=WHITE)
        return image

    image = Image.new("RGB", (240, 135), BG)
    draw = ImageDraw.Draw(image)

    def center(y, text, size, color=WHITE):
        draw.text((120, y), text, anchor="mt", font=font(size), fill=color)

    if reset_complete:
        center(27, "RESET", 42, MINT)
        center(82, "RELEASE BOTH BUTTONS", 15)
    elif reset_progress is not None:
        center(6, "HOLD BOTH", 34, MINT)
        for x, label in ((8, "TOP"), (124, "BOTTOM")):
            draw.rounded_rectangle((x, 52, x + 108, 91), radius=5,
                                   fill="#284038" if reset_progress else "#172832",
                                   outline=MINT, width=2)
            draw.text((x + 54, 72), label, anchor="mm", font=font(20), fill=WHITE)
        action = "CALIBRATE" if game.stage == Stage.READY else "RESET"
        center(101, f"2 SEC TO {action}", 16)
        draw.rectangle((8, 124, 231, 130), fill="#263941")
        if reset_progress:
            draw.rectangle((8, 124, 8 + int(223 * reset_progress), 130), fill=MINT)
    return image
