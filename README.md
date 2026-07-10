# Un-Pixelate

A high-fidelity PNG to SVG vector converter.

## Installation

Ensure you have [uv](https://github.com/astral-sh/uv) installed. Then run:

```bash
uv sync
```

This will automatically create a virtual environment and install all dependencies.

## Usage

You can run the converter using `uv run unpixelate`:

```bash
uv run unpixelate <input_path.png> <output_path.svg>
```

### Engines

- **Pixel-Perfect (`--engine pixel`, default)**: 
  Translates each pixel (or merged groups of identical pixels) exactly to SVG rectangles. Ideal for pixel art, text, and flat-color images where 100% fidelity is required.
  
- **Vector Tracing (`--engine trace`)**: 
  Applies curve fitting and contour simplification. Ideal for photos, illustrations, and logos where smooth vectors are preferred.

### Examples

```bash
# Convert pixel-perfect (default)
uv run unpixelate input.png output.svg

# Convert using vector tracing
uv run unpixelate input.png output.svg --engine trace
```

To see all options (such as color precision, corner thresholds, speckle filters, and path details for the tracing engine):

```bash
uv run unpixelate --help
```

## Running Tests

Run the test suite using:

```bash
uv run pytest
```
