#!/usr/bin/env python3
"""Render the workshop build guide. Requires ReportLab and DejaVu Sans."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = letter
MARGIN = 40
CONTENT_WIDTH = WIDTH - 2 * MARGIN
INK = HexColor("#222b35")
BLUE = HexColor("#134e79")
MUTED = HexColor("#465767")
LINE = HexColor("#bbc9d4")
PALE = HexColor("#eef4f8")
WHITE = HexColor("#ffffff")
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("Guide", FONT_DIR / "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("GuideBold", FONT_DIR / "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("Guide", normal="Guide", bold="GuideBold")


class Guide:
    def __init__(self):
        self.pdf = Canvas(str(HERE / "build-guide.pdf"), pagesize=letter)
        self.pdf.setTitle("The Last Transmission — Maker Lab Build Guide")
        self.pdf.setSubject("Illustrated assembly and fit checks")

    def box(self, x, top, w, h, fill=WHITE, stroke=LINE, radius=0):
        self.pdf.setFillColor(fill)
        self.pdf.setStrokeColor(stroke)
        if radius:
            self.pdf.roundRect(x, HEIGHT - top - h, w, h, radius, fill=1, stroke=1)
        else:
            self.pdf.rect(x, HEIGHT - top - h, w, h, fill=1, stroke=1)

    def line(self, x1, y1, x2, y2, color=LINE, weight=1):
        self.pdf.setLineWidth(weight)
        self.pdf.setStrokeColor(color)
        self.pdf.line(x1, HEIGHT - y1, x2, HEIGHT - y2)

    def circle(self, x, y, radius, fill=WHITE, stroke=BLUE):
        self.pdf.setLineWidth(1)
        self.pdf.setFillColor(fill)
        self.pdf.setStrokeColor(stroke)
        self.pdf.circle(x, HEIGHT - y, radius, fill=1, stroke=1)

    def label(self, x, top, value, size=10, color=INK, bold=False):
        self.pdf.setFont("GuideBold" if bold else "Guide", size)
        self.pdf.setFillColor(color)
        self.pdf.drawString(x, HEIGHT - top - size * .8, value)

    def para(self, x, y, value, width=CONTENT_WIDTH, size=10, leading=14, color=INK):
        style = ParagraphStyle("guide", fontName="Guide", fontSize=size, leading=leading,
                               alignment=TA_LEFT, textColor=color)
        paragraph = Paragraph(value, style)
        _, height = paragraph.wrap(width, HEIGHT)
        paragraph.drawOn(self.pdf, x, HEIGHT - y - height)
        return y + height

    def page(self, number, title, subtitle):
        self.label(MARGIN, 35, "THE LAST TRANSMISSION  /  MAKER LAB", 10, BLUE, True)
        self.label(MARGIN, 56, title, 27, INK, True)
        end = self.para(MARGIN, 93, subtitle, size=10, color=MUTED)
        assert end <= 124
        self.line(MARGIN, 123, WIDTH - MARGIN, 123)
        self.line(MARGIN, 745, WIDTH - MARGIN, 745)
        self.label(MARGIN, 757, "BUILD GUIDE  •  ILLUSTRATIONS NOT TO SCALE", 8, MUTED)
        self.label(WIDTH - MARGIN - 31, 756, f"{number} / 4", 9, BLUE, True)

    def panel(self, top, label, content, height=66):
        self.box(MARGIN, top, CONTENT_WIDTH, height, PALE, LINE, 6)
        self.label(MARGIN + 12, top + 10, label, 10, BLUE, True)
        end = self.para(MARGIN + 12, top + 25, content, CONTENT_WIDTH - 24, 9.5, 13.5)
        assert end <= top + height - 7, label

    def step(self, top, number, heading, content, art=None, height=67):
        x = MARGIN
        self.circle(x + 12, top + 12, 12, BLUE, BLUE)
        self.label(x + (8.5 if number < 10 else 5), top + 6, str(number), 10, WHITE, True)
        self.label(x + 33, top + 2, heading, 12, INK, True)
        limit = 382 if art else CONTENT_WIDTH - 34
        end = self.para(x + 33, top + 21, content, limit)
        assert end <= top + height - 1, heading
        if art:
            art(x + 423, top + 1)
        self.line(x + 32, top + height, WIDTH - MARGIN, top + height)

    def checks(self, top, title, entries):
        self.label(MARGIN, top, title, 10, BLUE, True)
        for i, content in enumerate(entries):
            y = top + 18 + 16 * i
            self.box(MARGIN, y + 1, 9, 9)
            self.label(MARGIN + 15, y, content, 9.5)
        assert top + 18 + 16 * len(entries) <= 741

    def shelf(self, x, y, width, h=5):
        self.box(x, y, width, h, PALE, BLUE, 1)

    def fit(self, x, y):
        for index in range(3):
            x0 = x + 15 + 31 * index
            self.circle(x0, y + 19, 12, PALE)
            self.circle(x0, y + 19, 6)
            self.line(x0 + 3, y + 14, x0 + 3, y + 24, BLUE)
            for dot in range(index + 1):
                self.circle(x0 + 4 * (dot - index / 2), y + 39, 1, BLUE)

    def encoder_mount(self, x, y):
        self.shelf(x + 4, y + 7, 101)
        self.shelf(x + 15, y + 51, 79)
        for px in (x + 23, x + 85):
            self.box(px, y + 12, 6, 39, WHITE, BLUE)
        self.shelf(x + 39, y + 39, 32)
        for px in (x + 43, x + 61):
            self.box(px, y + 44, 5, 7, WHITE, BLUE)
        self.box(x + 50, y + 30, 10, 9, PALE, BLUE)
        self.line(x + 55, y + 20, x + 55, y + 30, BLUE, 2)

    def raised_disk(self, x, y):
        self.shelf(x + 3, y + 31, 24)
        self.shelf(x + 81, y + 31, 24)
        self.shelf(x + 3, y + 36, 102)
        self.shelf(x + 30, y + 19, 48)
        self.box(x + 48, y + 24, 12, 17, WHITE, BLUE)
        self.line(x + 54, y + 2, x + 54, y + 14, BLUE)
        self.line(x + 50, y + 10, x + 54, y + 14, BLUE)
        self.line(x + 54, y + 14, x + 58, y + 10, BLUE)
        for px, yy in ((91, 19), (91, 31)):
            self.line(x + px - 4, y + yy, x + px + 4, y + yy, BLUE)
        self.line(x + 91, y + 19, x + 91, y + 31, BLUE)
        self.label(x + 63, y + 2, "4–6 mm", 7.5, BLUE, True)

    def jack(self, x, y):
        self.shelf(x + 4, y + 18, 101)
        self.box(x + 44, y + 10, 21, 8, WHITE, BLUE, 2)
        self.box(x + 49, y + 23, 11, 18, WHITE, BLUE)
        self.box(x + 45, y + 24, 19, 6, PALE, BLUE)
        self.line(x + 54, y + 41, x + 54, y + 52, BLUE, 2)
        self.line(x + 69, y + 27, x + 90, y + 27, BLUE)
        self.label(x + 78, y + 17, "nut", 7.5, BLUE)

    def button(self, x, y):
        self.shelf(x + 4, y + 16, 40)
        self.shelf(x + 65, y + 16, 40)
        self.shelf(x + 15, y + 40, 80)
        for xx in (x + 27, x + 77):
            self.box(xx - 3, y + 21, 6, 19, WHITE, BLUE)
            self.line(xx, y + 12, xx, y + 49, BLUE)
            self.line(xx - 4, y + 12, xx + 4, y + 12, BLUE)
            self.line(xx - 4, y + 49, xx + 4, y + 49, BLUE)
        self.box(x + 48, y + 10, 13, 30, PALE, BLUE, 2)

    def receiver(self, x, y):
        self.shelf(x + 4, y + 15, 101)
        self.shelf(x + 4, y + 49, 101)
        for px in (x + 15, x + 88):
            self.box(px, y + 20, 6, 29, WHITE, BLUE)
            self.line(px + 3, y + 11, px + 3, y + 58, BLUE)
        self.shelf(x + 28, y + 42, 55, 3)
        self.box(x + 35, y + 9, 18, 6, WHITE, BLUE, 2)
        self.box(x + 64, y + 11, 16, 5, PALE, BLUE)
        self.line(x + 44, y + 14, x + 44, y + 33, BLUE, 2)
        self.box(x + 39, y + 33, 10, 9, WHITE, BLUE)

    def pin_table(self, top):
        self.label(MARGIN, top, "JACK HARNESS", 10, BLUE, True)
        self.para(MARGIN, top + 15, "Put one <b>1 kΩ series resistor on each of the eight wires</b>.",
                  size=9.5)
        x = MARGIN
        y = top + 32
        for i, value in enumerate(("Source", "BCM", "Pin", "Destination", "BCM", "Pin")):
            self.label(x + (0, 114, 175, 254, 385, 446)[i], y, value, 9, MUTED, True)
        rows = (
            ("Voice", "6", "31", "Port 1", "20", "38"),
            ("Beacon", "12", "32", "Port 2", "16", "36"),
            ("Sensor", "13", "33", "Port 3", "26", "37"),
            ("Distress", "19", "35", "Port 4", "21", "40"),
        )
        for i, row in enumerate(rows):
            yy = y + 15 + 16 * i
            self.line(x, yy - 4, WIDTH - MARGIN, yy - 4)
            for dx, value in zip((0, 114, 175, 254, 385, 446), row):
                self.label(x + dx, yy, value, 9.5)
        self.para(x, y + 83, "Pin = physical position on the Pi’s 40-pin header.", size=8.5, color=MUTED)

    def finish_page(self):
        self.pdf.showPage()


def build():
    g = Guide()
    g.page(1, "Encoder first", "Fit the D-shaft hub, then get the dial spinning and clicking on the bench.")
    g.panel(135, "BRING TO THE BENCH",
            "Actual case and electronics, calipers, PETG, laser-approved scrap, 3 mm / 6 mm plywood, "
            "M2.5 and M3 hardware, nylon spacers, washers, locknuts, heat-shrink, multimeter.", 61)
    g.step(205, 1, "Print the shaft-fit plugs",
           "Slice <b>decoder-shaft-fit.stl</b> in mm, openings up. Try three dots first, then smaller. "
           "Pick a plug that seats by hand, grips the flat without slip, and pulls off without forcing it.", g.fit)
    g.step(284, 2, "Start the hub print. Cut the dial parts while it runs.",
           "Print <b>decoder-hub.stl</b> after the two-dot plug fits. If another plug fits better, regenerate "
           "with the matching allowance. Laser <b>decoder-face.svg</b> in 3 mm and <b>decoder-support.svg</b> "
           "in 6 mm stock. At 100%, the disk is Ø100 mm.", height=74)
    g.step(370, 3, "Bolt the encoder under the backer",
           "Use four M2.5 fasteners and <b>5 mm insulating spacers</b> under the PCB. "
           "Hang the tray on two <b>18 mm M3 posts</b> using flush screw heads on top of the backer. "
           "Point the Qwiic sockets toward the tray’s long edges.", g.encoder_mount)
    g.step(449, 4, "Add the fixed ring and the moving disk",
           "Bolt the ring to the backer. Use two M3 × 12 mm low-profile screws and locknuts to attach "
           "the disk to the flat face of the hub. Fully seat the hub on the D-shaft. Aim for "
           "<b>4–6 mm above the fixed ring</b>.", g.raised_disk)
    g.step(528, 5, "Prove the click before mounting it in the case",
           "Press the engraved center. At full click, keep at least 1 mm below the disk and confirm "
           "the hub clears the bushing. Adjust both tray posts equally if you need to level or lift it. "
           "Set Triangle to 1 for later calibration.", height=72)
    g.checks(622, "MOVE ON WHEN", (
        "Disk rotates fully, clicks, springs back, and holds its alignment.",
        "Backer, plugs, and raised dial clear the closed case lid.",
        "If the print is still running, cut the patch coupon while you wait.",
    ))
    g.para(MARGIN, 698, "<b>Fit overrides</b> · One dot = 0.05 mm, two = 0.15 mm, three = 0.25 mm. "
           "In the decoder folder, run <b>python3 build_decoder.py --fit-allowance 0.05</b> for the one-dot hub.",
           size=9, leading=13)
    g.finish_page()

    g.page(2, "Patch panel second", "Fit real jacks in scrap first. Label the harness before closing the case.")
    g.step(138, 6, "Cut and check the fit coupon",
           "Cut <b>patch-panel-fit-coupon.svg</b> in your chosen stock. Find the smallest opening that fits "
           "the jack and test the washer and nut. The supplied face uses Ø8 mm. Regenerate it if needed.",
           g.jack, 75)
    g.step(224, 7, "Cut the final patch face",
           "Import <b>patch-panel.svg</b> at 100% in mm. Verify 175 × 152 mm. Engrave filled black first. "
           "Through-cut red interiors next and the outline last. Use 5–6 mm stock if the threads engage. "
           "For 3 mm stock, brace the center span.", height=69)
    g.step(305, 8, "Fasten the jacks and Transmit board",
           "Use each jack’s own nut and washer. Run two screws through the face, equal nylon spacers, "
           "and the button board. Set the green cap slightly proud. Support the panel on rails "
           "or through its six M3 mounts.", g.button, 72)
    g.step(389, 9, "Build the harness on the bench",
           "Power the Pi off. Label both ends, fit and insulate the eight resistors, then measure "
           "each lead before connecting it. Check adjacent leads for shorts. Leave slack so the "
           "panel can lift out. Plug the green button into Qwiic.", height=71)
    g.pin_table(476)
    g.checks(620, "MOVE ON WHEN", (
        "Plugging and unplugging a cable does not twist a jack or flex the panel.",
        "Transmit clicks and returns. Each jack lead reads about 1 kΩ end to end.",
    ))
    g.para(MARGIN, 680, "<b>Jack size override</b> · In the patch-panel folder, run "
           "<b>python3 make_panel.py --jack-dia 7.5 --output-dir /tmp/patch-test</b>, "
           "substituting your measured diameter in mm.", size=9, leading=13)
    g.finish_page()

    g.page(3, "Receiver and case", "Assemble the receiver with the current screen on the bench. Fit all three modules before drilling the case.")
    g.step(138, 10, "Mount the Pi and joystick on the carrier",
           "Cut <b>receiver-carrier.svg</b> in 6 mm stock. Fit the Pi on four insulating M2.5 standoffs. "
           "Use four M3 screws and nylon spacers for the joystick PCB. Leave access to the Pi ports "
           "and strap slack at the carrier slots.", height=72)
    g.step(222, 11, "Dry-fit the top and leave the screen choice open",
           "Fit the Mini PiTFT and support its mounting corner. The current <b>receiver-faceplate.svg</b> "
           "uses 3 mm stock. Start with four <b>26 mm M3 standoffs</b> between the plates and screws from "
           "both faces. Use a scrap top if the screen is still undecided.", g.receiver, 80)
    g.step(310, 12, "Set all three modules into the case",
           "Dry-fit receiver, decoder and patch panel from left to right. Sweep the joystick, reach both "
           "screen buttons, and plug in a patch cable to check space. Screw the modules to case rails or "
           "posts. Route and tie bundles with enough slack to lift the panels.", height=73)
    g.step(395, 13, "Connect and power up",
           "With power off, connect PiTFT → joystick → encoder → green button on Qwiic. Attach the "
           "GPIO harness, USB speaker, and optional USB mic. Check lid clearance. Leave the joystick "
           "centered at startup.", height=70)
    g.panel(481, "START THE PI GAME",
            "From the repository run <b>cd &quot;Final Project/end-to-end&quot;</b>, then <b>bash run_pi.sh</b>. "
            "Use the end-to-end README for first-time setup. Put the printed attribute legend and "
            "blank notes from player page 5 near the dial.", 76)
    g.checks(566, "SELF-GUIDED PLAYTHROUGH", (
        "Home Triangle to 1. Press the dial, make one full clockwise turn, and press again.",
        "Listen to the briefing. Top replays it. Bottom starts tuning.",
        "Release the stick on each match. Bottom starts signal 2 after record A.",
        "Use both records and press the dial. Bottom advances from Dispatch A to B to the patch screen.",
        "Decode using the legend. Connect the four routes and press green to contact Ellis.",
        "Top cancels the mission. Bottom proceeds. Either choice ends the game.",
        "Cancel halts deployment. Proceed ends with a missed check-in and lost contact.",
        "Hold both screen buttons for two seconds to reset. Check both endings on separate runs.",
    ))
    g.finish_page()

    g.page(4, "Leave room to change it", "Get one successful run on the current hardware before cutting new openings.")
    g.panel(137, "LARGER SCREEN",
            "Bench-test the display first. Record the model, resolution and connector, then measure the "
            "outer body, visible area, mounting holes, and connector clearance. Keep two buttons "
            "accessible for browsing, reporting, and reset. The game renders at <b>240 × 135</b> and drives an "
            "SPI Mini PiTFT. A different display may need software and faceplate changes. Use a scrap "
            "faceplate or removable bezel until both are settled.", 105)
    g.panel(255, "OPTIONAL MICROPHONE / PUSH TO TALK",
            "Test a USB mic before drilling. Install <b>pocketsphinx</b> and use <b>arecord -L</b> to find "
            "the ALSA capture name. In the game folder, launch with "
            "<b>bash run_pi.sh --mic-device plughw:CARD=Device,DEV=0</b> using your capture name. "
            "Once Ellis answers, release green, then hold it again. Say <b>“Cancel the mission”</b> or "
            "<b>“Proceed with the mission”</b> and release to send. An unclear report can be retried or "
            "sent with a screen button.", 115)
    g.panel(381, "CHANGE ONE THING PER PLAYTEST",
            "Try clue wording, waveform difficulty, or the wheel press cue one at a time. Watch a new "
            "player start and finish without coaching. Record where they stop, what they try, and the "
            "smallest change to test next. Use an overlay or scrap part before recutting a finished panel.", 78)
    g.label(MARGIN, 480, "BENCH MEASUREMENTS", 10, BLUE, True)
    entries = (
        "D-shaft fit dots / measured disk rise",
        "Jack hole / stock thickness / button spacer",
        "Display model / opening / button access",
        "Mic capture name / report recognition",
        "Observed player snag / next change",
    )
    for i, entry in enumerate(entries):
        y = 502 + 41 * i
        g.label(MARGIN, y, entry, 9, MUTED)
        g.line(MARGIN, y + 25, WIDTH - MARGIN, y + 25)
    g.finish_page()
    g.pdf.save()


if __name__ == "__main__":
    build()
