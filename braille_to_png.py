from pathlib import Path
import argparse
import sys

from PIL import Image, ImageDraw

DEFAULT_OUTPUT_FILE = Path("dot_art.png")
DEFAULT_COLOR = "#000000"
DEFAULT_EXPORT_FORMAT = "png"
SUPPORTED_EXPORT_FORMATS = {
    "png": "PNG",
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "pdf": "PDF",
    "webp": "WEBP",
}

if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8")

# Art appearance
DOT_RADIUS = 7
CELL_WIDTH = 34
CELL_HEIGHT = 58
MARGIN = 50

# Positions of the 8 dots in a Braille cell:
# 1 4
# 2 5
# 3 6
# 7 8
DOT_POSITIONS = {
    0x01: (10, 9),   # dot 1
    0x02: (10, 22),  # dot 2
    0x04: (10, 35),  # dot 3
    0x40: (10, 48),  # dot 7
    0x08: (24, 9),   # dot 4
    0x10: (24, 22),  # dot 5
    0x20: (24, 35),  # dot 6
    0x80: (24, 48),  # dot 8
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert Braille/dot art to PNG without losing alignment."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        type=Path,
        help="Text file with the art. If omitted, reads pasted art from the terminal.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_FILE,
        help=f"Output file. Default: {DEFAULT_OUTPUT_FILE}",
    )
    parser.add_argument(
        "-c",
        "--color",
        help="Dot color as a hex value, like #FFFFFF or #ff6600.",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=sorted(SUPPORTED_EXPORT_FORMATS),
        help="Export format: png, jpg, jpeg, pdf, or webp.",
    )
    return parser.parse_args()


def is_braille(character: str) -> bool:
    codepoint = ord(character)
    return 0x2800 <= codepoint <= 0x28FF


def parse_hex_color(value: str) -> tuple[int, int, int, int]:
    hex_value = value.strip()

    if hex_value.startswith("#"):
        hex_value = hex_value[1:]

    if len(hex_value) != 6:
        raise ValueError("Color must use 6 hex digits, for example #FFFFFF.")

    try:
        red = int(hex_value[0:2], 16)
        green = int(hex_value[2:4], 16)
        blue = int(hex_value[4:6], 16)
    except ValueError as error:
        raise ValueError("Color must be a valid hex value, for example #FFFFFF.") from error

    return red, green, blue, 255


def ask_for_color(color_arg: str | None) -> tuple[int, int, int, int]:
    if color_arg is not None:
        return parse_hex_color(color_arg)

    if not sys.stdin.isatty():
        return parse_hex_color(DEFAULT_COLOR)

    while True:
        color_text = input(f"Dot color [{DEFAULT_COLOR}]: ").strip() or DEFAULT_COLOR

        try:
            return parse_hex_color(color_text)
        except ValueError as error:
            print(error)


def ask_for_export_format(format_arg: str | None) -> str:
    if format_arg is not None:
        return normalize_export_format(format_arg)

    if not sys.stdin.isatty():
        return DEFAULT_EXPORT_FORMAT

    options = ", ".join(sorted(SUPPORTED_EXPORT_FORMATS))

    while True:
        export_format = (
            input(f"Export format ({options}) [{DEFAULT_EXPORT_FORMAT}]: ").strip()
            or DEFAULT_EXPORT_FORMAT
        )

        try:
            return normalize_export_format(export_format)
        except ValueError as error:
            print(error)


def normalize_export_format(value: str) -> str:
    export_format = value.strip().lower().lstrip(".")

    if export_format not in SUPPORTED_EXPORT_FORMATS:
        raise ValueError(
            "Format must be one of: " + ", ".join(sorted(SUPPORTED_EXPORT_FORMATS))
        )

    return "jpg" if export_format == "jpeg" else export_format


def output_path_for_format(output_file: Path, export_format: str) -> Path:
    extension = ".jpg" if export_format == "jpg" else f".{export_format}"

    if output_file.suffix.lower() != extension:
        return output_file.with_suffix(extension)

    return output_file


def save_image(image: Image.Image, output_file: Path, export_format: str) -> None:
    pillow_format = SUPPORTED_EXPORT_FORMATS[export_format]

    if export_format in {"jpg", "pdf"}:
        background = Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image, mask=image.getchannel("A"))
        background.save(output_file, pillow_format)
        return

    image.save(output_file, pillow_format)


def read_art(input_file: Path | None) -> str:
    if input_file is not None:
        if not input_file.exists():
            raise FileNotFoundError(f"File not found: {input_file.resolve()}")
        return input_file.read_text(encoding="utf-8")

    if sys.stdin.isatty():
        print("Paste your Braille art below.")
        print("When you are done, type END on a new line and press Enter.")
        print()
        lines = []

        while True:
            try:
                line = input()
            except EOFError:
                break

            if line == "END":
                break

            lines.append(line)

        return "\n".join(lines)

    return sys.stdin.read()


def main():
    args = parse_args()
    color = ask_for_color(args.color)

    text = read_art(args.input_file).replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")

    # Remove only the final empty line, common after saving or pasting text.
    if lines and lines[-1] == "":
        lines.pop()

    if not lines:
        raise ValueError("No art was provided.")

    unexpected_chars = sorted(
        {
            f"U+{ord(char):04X}"
            for line in lines
            for char in line
            if char != " " and not is_braille(char)
        }
    )

    if unexpected_chars:
        raise ValueError(
            "Found characters that are not Braille cells or normal spaces: "
            + ", ".join(unexpected_chars)
            + "\nRemove them from the art to avoid unexpected pixels."
        )

    columns = max(len(line) for line in lines)
    rows = len(lines)

    image_width = MARGIN * 2 + columns * CELL_WIDTH
    image_height = MARGIN * 2 + rows * CELL_HEIGHT

    image = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    for row_index, line in enumerate(lines):
        padded_line = line.ljust(columns, " ")

        for column_index, char in enumerate(padded_line):
            if char == " ":
                continue

            # U+2800 is the blank Braille cell.
            pattern = ord(char) - 0x2800

            base_x = MARGIN + column_index * CELL_WIDTH
            base_y = MARGIN + row_index * CELL_HEIGHT

            for bit, (offset_x, offset_y) in DOT_POSITIONS.items():
                if pattern & bit:
                    center_x = base_x + offset_x
                    center_y = base_y + offset_y

                    draw.ellipse(
                        (
                            center_x - DOT_RADIUS,
                            center_y - DOT_RADIUS,
                            center_x + DOT_RADIUS,
                            center_y + DOT_RADIUS,
                        ),
                        fill=color,
                    )

    export_format = ask_for_export_format(args.format)
    output_file = output_path_for_format(args.output, export_format)

    save_image(image, output_file, export_format)
    print(f"{export_format.upper()} created successfully: {output_file.resolve()}")


if __name__ == "__main__":
    main()
