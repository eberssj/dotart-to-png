# Braille to PNG

Convert Braille/dot art pasted in the terminal, or stored in a text file, into a transparent PNG image.

The script preserves Braille blank cells, line widths, and alignment so the output image does not collapse or break.

## Requirements

- Python 3.10 or newer
- Pillow

Install Pillow with:

```powershell
python -m pip install Pillow
```

## Usage

Run the script:

```powershell
python .\braille_to_png.py
```

The script first asks for the dot color:

```text
Dot color [#000000]:
```

Type a hex color like `#FFFFFF`, or press `Enter` to use the default black color.

After that, paste your Braille art into the terminal. When you are done, type `END` on a new line and press `Enter`.

The script then asks for the export format:

```text
Export format (jpeg, jpg, pdf, png, webp) [png]:
```

Type `png`, `jpg`, `pdf`, or `webp`. Press `Enter` to use PNG.

By default, the script creates:

```text
dot_art.png
```

## Choose the Output File

```powershell
python .\braille_to_png.py -o output.png
```

If you choose a different export format, the script updates the extension automatically. For example, choosing `pdf` with `-o output.png` saves `output.pdf`.

## Choose the Dot Color

By default, the script asks for the color in the terminal.

You can also skip the question by passing a hex color with `--color` or `-c`.

White:

```powershell
python .\braille_to_png.py --color "#FFFFFF" -o white_art.png
```

Orange:

```powershell
python .\braille_to_png.py -c "#FF6600" -o orange_art.png
```

## Choose the Export Format

By default, the script asks for the export format after you paste the art.

You can also skip the question with `--format` or `-f`.

PNG:

```powershell
python .\braille_to_png.py --format png -o art.png
```

PDF:

```powershell
python .\braille_to_png.py --format pdf -o art.pdf
```

JPG:

```powershell
python .\braille_to_png.py --format jpg -o art.jpg
```

## Use a Text File

Save the Braille art in a UTF-8 text file, then pass the file path:

```powershell
python .\braille_to_png.py art.txt -o output.pdf -c "#FFFFFF" -f pdf
```

## Notes for Windows Terminal

If pasted Braille characters turn into `?`, your terminal is not sending Unicode correctly. Use Windows Terminal or set the console to UTF-8 before running the script:

```powershell
chcp 65001
```
