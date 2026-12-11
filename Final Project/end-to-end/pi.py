"""Pi wiring for the receiver display, I2C controls, and direct GPIO panel."""
from statistics import median
from time import sleep

from game import EMPTY_PANEL, Input, Stage
from inputs import Controls, Stable

# Voice, Beacon, Sensor, Distress, then Ports 1–4 (BCM numbering).
SOCKET_PINS = (6, 12, 13, 19, 20, 16, 26, 21)


class PiDisplay:
    def __init__(self, stack):
        import board
        from adafruit_rgb_display import st7789
        from digitalio import DigitalInOut

        backlight, cs, dc = [
            stack.enter_context(DigitalInOut(pin)) for pin in (board.D22, board.D5, board.D25)
        ]
        backlight.switch_to_output(value=True)
        self.display = st7789.ST7789(
            board.SPI(), cs=cs, dc=dc, rst=None, baudrate=64000000,
            width=135, height=240, x_offset=53, y_offset=40, rotation=90,
        )

    def show(self, image):
        self.display.image(image)


class PatchPanel:
    def __init__(self, stack, pins):
        import digitalio

        self.pull_up = digitalio.Pull.UP
        self.pins = [stack.enter_context(digitalio.DigitalInOut(pin)) for pin in pins]
        for pin in self.pins:
            pin.switch_to_input(pull=self.pull_up)

    def scan(self):
        mapping = []
        for source, pin in enumerate(self.pins):
            # The remaining seven nodes are always inputs while this node drives low.
            try:
                pin.switch_to_output(value=False)
                sleep(0.003)
                mapping.append(tuple(
                    target for target, peer in enumerate(self.pins)
                    if source != target and not peer.value
                ))
            finally:
                pin.switch_to_input(pull=self.pull_up)
        return tuple(mapping)


class DecoderWheel:
    def __init__(self, address):
        import board
        from adafruit_seesaw import rotaryio, seesaw

        self.device = seesaw.Seesaw(board.I2C(), addr=address)
        self.device.pin_mode(24, self.device.INPUT_PULLUP)
        self.encoder = rotaryio.IncrementalEncoder(self.device)

    @property
    def pressed(self):
        return not self.device.digital_read(24)

    @property
    def position(self):
        return self.encoder.position

    @position.setter
    def position(self, value):
        self.encoder.position = value


class PiInputs:
    def __init__(self, stack, args):
        import board
        import digitalio
        import qwiic_button
        import qwiic_joystick

        self.joystick = qwiic_joystick.QwiicJoystick()
        if not self.joystick.connected:
            raise RuntimeError("Qwiic joystick missing")
        self.joystick.begin()
        self.green = qwiic_button.QwiicButton(args.green_address)
        if not self.green.begin():
            raise RuntimeError(f"Green Qwiic button missing at {args.green_address:#04x}")
        self.wheel = DecoderWheel(args.encoder_address)

        pins = (board.D24, board.D23) if args.swap_screen else (board.D23, board.D24)
        self.screen = {}
        for action, gpio in zip(("prev", "next"), pins):
            pin = stack.enter_context(digitalio.DigitalInOut(gpio))
            pin.switch_to_input(pull=digitalio.Pull.UP)
            self.screen[action] = pin
        self.panel = PatchPanel(stack, [getattr(board, f"D{number}") for number in SOCKET_PINS])
        self.wiring = Stable(0.35)
        self.controls = Controls()

        readings = []
        for _ in range(15):
            readings.append(self.joystick.horizontal)
            sleep(0.012)
        self.center = median(readings)
        self.sign = -1 if args.invert_x else 1

    @staticmethod
    def axis(raw, center):
        span = max(1, 1023 - center if raw >= center else center)
        return max(-1, min(1, (raw - center) / span))

    def read(self, now, stage):
        held = {action for action, pin in self.screen.items() if not pin.value}
        if self.wheel.pressed:
            held.add("wheel")
        if self.green.is_button_pressed():
            held.add("green")
        press = self.controls.update(held, now)
        if stage in (Stage.PATCH, Stage.DECODER):
            self.wiring.update(self.panel.scan(), now)
        if press == "reset":
            self.wiring = Stable(0.35)

        x = 0
        if stage == Stage.SIGNAL:
            x = self.axis(self.joystick.horizontal, self.center) * self.sign
        return Input(
            now=now, position=self.wheel.position, x=x, pressed=press,
            panel=self.wiring.value or EMPTY_PANEL, panel_stable=self.wiring.settled,
            reset_progress=self.controls.reset_progress(now),
        )

    def set_wheel_position(self, position):
        self.wheel.position = position
