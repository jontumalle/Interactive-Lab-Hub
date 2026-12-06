"""Draw the lid display as a secure audio terminal."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from game import DISPATCHES, ENDINGS, RECORDS, Stage
from screen import dispatch_symbol, font

SIZE = (880, 495)
BG = "#080f10"
PANEL = "#111c1a"
BORDER = "#334944"
ACCENT = "#a6edbd"
DIM = "#91aea4"
INK = "#e5f1e8"
AMBER = "#ffc785"
PORTRAIT = Path(__file__).with_name("ellis-contact.jpg")


@lru_cache
def mono(size):
    return ImageFont.truetype("DejaVuSansMono-Bold.ttf", size)


@lru_cache(maxsize=1)
def portrait():
    with Image.open(PORTRAIT) as source:
        face = ImageOps.fit(source.convert("L"), (158, 158), Image.Resampling.LANCZOS)
    return ImageOps.colorize(face, "#07100d", "#c2f5d0")


def briefing(game):
    stage = game.stage
    if game.clue in DISPATCHES:
        letter, sources = DISPATCHES[game.clue]
        return f"Encrypted dispatch {letter}", sources, "PiTFT buttons   Previous / Next"
    if game.clue is not None:
        return f"Diagnostic record {'AB'[game.clue]}", RECORDS[game.clue], (
            "Acquiring next signal" if stage == Stage.RECORD else "PiTFT buttons   Previous / Next"
        )
    if stage == Stage.HOME:
        return "Align the wheel", ("Set Triangle to 1.", "Press the dial to confirm."), ""
    if stage == Stage.CALIBRATE:
        return "Calibrate the dial", ("Turn exactly once clockwise.",
                                     "Stop at Triangle to 1, then press."), ""
    if stage == Stage.BRIEFING:
        return "Emergency briefing", ("Vale gave the field team's names", "to a rival spy service.",
                                       "Warn Director Ellis before the trap."), "Receiver opens after the briefing"
    if stage == Stage.SIGNAL:
        return f"Signal {game.signal + 1} of 2", ("Carrier lock pending.",), ""
    if stage == Stage.DECODER:
        return "Decoder checks 2 of 2", (*RECORDS[0], *RECORDS[1]), "Use both records. Press the dial to confirm."
    if stage == Stage.PATCH:
        count = sum(bool(peers) for peers in game.panel[:4])
        return "Patch the transmitter", (f"Channels connected   {count} / 4",
                                         "Press the green button to transmit."), "PiTFT buttons   Previous / Next"
    if stage == Stage.TALK:
        mic = ("Release green to send." if game.talking else "Hold green to speak.") if game.voice_enabled else ""
        return "Go ahead with your report", ("Top button        Cancel the mission",
                                             "Bottom button   Proceed with the mission"), mic
    title, *message = ENDINGS[game.ending]
    return title.capitalize(), message, "Hold both PiTFT buttons to reset"


def render_radio(game, activity=None):
    image = Image.new("RGB", SIZE, BG)
    draw = ImageDraw.Draw(image)

    def text(x, y, value, size, color=INK, fixed=False):
        draw.text((x, y), value, font=mono(size) if fixed else font(size), fill=color)

    stage = game.stage
    ellis = stage in (Stage.DECODER, Stage.PATCH, Stage.TALK, Stage.COMPLETE)
    link = {
        Stage.HOME: "STANDBY", Stage.CALIBRATE: "STANDBY", Stage.BRIEFING: "INCOMING",
        Stage.SIGNAL: "ACQUIRING", Stage.RECORD: "RECEIVING", Stage.DECODER: "LISTEN ONLY",
        Stage.PATCH: "LISTEN ONLY", Stage.TALK: "MIC OPEN" if game.talking else "CONNECTED",
        Stage.COMPLETE: "CALL ENDED",
    }[stage]
    text(23, 18, "LAST TRANSMISSION", 22, ACCENT, fixed=True)
    draw.ellipse((660, 27, 670, 37), fill=AMBER if game.talking else ACCENT)
    text(681, 19, link, 19, AMBER if game.talking else ACCENT, fixed=True)
    draw.line((23, 59, 857, 59), fill=BORDER, width=2)

    draw.rounded_rectangle((23, 78, 205, 462), radius=7, fill=PANEL, outline=BORDER, width=2)
    draw.rectangle((34, 89, 193, 248), outline=BORDER)
    if ellis and PORTRAIT.is_file():
        image.paste(portrait(), (35, 90))
    else:
        for radius in (26, 47, 66):
            draw.arc((114 - radius, 169 - radius, 114 + radius, 169 + radius),
                     205, 335, fill=BORDER, width=2)
        draw.ellipse((109, 165, 119, 175), fill=ACCENT)
        draw.line((114, 179, 114, 205), fill=ACCENT, width=2)
    text(37, 261, "DIRECTOR ELLIS" if ellis else "FIELD RECEIVER", 16, ACCENT, fixed=True)
    text(37, 287, "CONTROL" if ellis else "SECURE CHANNEL", 15, DIM, fixed=True)
    draw.line((35, 318, 193, 318), fill=BORDER)
    for index, height in enumerate((1, 2, 3, 2, 4, 5, 2, 4, 3, 2, 1, 3, 1)):
        bar = 5 if activity is None else 8 + ((height + activity * (index % 3 + 1)) % 6) * 6
        x = 39 + index * 12
        draw.rectangle((x, 369 - bar // 2, x + 5, 369 + bar // 2),
                       fill=BORDER if activity is None else ACCENT)
    text(37, 409, "VOICE CHANNEL", 15, DIM, fixed=True)

    title, lines, footer = briefing(game)
    title_color = AMBER if stage == Stage.COMPLETE and game.ending == "proceed" else INK
    text(230, 90, title, 37, title_color)
    draw.line((232, 150, 857, 150), fill=BORDER, width=2)
    for index, line in enumerate(lines):
        y = 179 + index * 43
        if game.clue in DISPATCHES:
            source, symbols = line
            text(233, y + 2, source, 31)
            for column, symbol in enumerate(symbols):
                dispatch_symbol(draw, symbol, 244 + 40 * column, y // 2 + 11, 2)
            if len(symbols) == 2:
                text(519, y + 4, "+", 27, ACCENT)
        else:
            text(233, y, line, 28)
    if game.status and stage != Stage.SIGNAL and game.status != "Dispatch unlocked":
        text(233, 365, game.status, 24, AMBER)
    draw.line((232, 414, 857, 414), fill=BORDER, width=2)
    if footer:
        text(233, 432, footer, 22, ACCENT)
    return image
