"""Store the signed wheel counts per turn for a zeroed encoder."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def calibration_path(address):
    root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return root / "last-transmission" / f"wheel-{address:02x}.json"


def load_turn(path):
    try:
        turn = json.loads(path.read_text(encoding="utf-8"))["counts_per_turn"]
    except FileNotFoundError:
        return None
    except (KeyError, TypeError) as exc:
        raise ValueError("missing wheel counts per turn") from exc
    if type(turn) is not int or not 8 <= abs(turn) <= 0x7fffffff:
        raise ValueError("invalid wheel counts per turn")
    return turn


def save_turn(path, turn, position, set_position):
    path.parent.mkdir(parents=True, exist_ok=True)
    file = NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    pending = Path(file.name)
    try:
        with file:
            json.dump({"counts_per_turn": turn}, file)
            file.flush()
            os.fsync(file.fileno())
        set_position(0)
        try:
            pending.replace(path)
        except OSError:
            set_position(position)
            raise
    finally:
        pending.unlink(missing_ok=True)
