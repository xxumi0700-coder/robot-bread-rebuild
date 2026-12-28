"""Write the one entry image: a friendly robot trying to bake bread (rebuild)."""

import shutil
from pathlib import Path

SOURCE = Path(__file__).with_name("robot-bread-rebuild.jpg")

MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)
OUTPUT_PATH = Path("/output/entry.png")


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read the width and height from a JPEG start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("source image is not a JPEG")
    index = 2
    while index + 9 < len(data):
        if data[index] != 0xFF:
            raise ValueError("corrupt JPEG segment marker")
        marker = data[index + 1]
        length = int.from_bytes(data[index + 2 : index + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[index + 5 : index + 7], "big")
            width = int.from_bytes(data[index + 7 : index + 9], "big")
            return width, height
        index += 2 + length
    raise ValueError("JPEG has no start-of-frame segment")


def validate_source(path: Path) -> None:
    """Fail loudly if the entry image breaks the size or dimension gate."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB limit")
    size = jpeg_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"image is {size[0]}x{size[1]}, expected 1024x1024")


def main() -> None:
    destination = OUTPUT_PATH
    try:
        validate_source(SOURCE)
    except (OSError, ValueError) as error:
        raise SystemExit(f"entry image rejected: {error}") from error
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, destination)
    written = destination.stat().st_size
    if written != SOURCE.stat().st_size:
        raise SystemExit("copied image size does not match the source")
    print(f"{destination} ({written} bytes, 1024x1024 JPEG)")


if __name__ == "__main__":
    main()
