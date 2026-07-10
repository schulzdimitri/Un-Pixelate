import os
from PIL import Image
import vtracer

class VectorizationError(Exception):
    pass

class PixelPerfectConverter:
    @staticmethod
    def convert(input_path: str, output_path: str) -> None:
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        try:
            with Image.open(input_path) as img:
                img = img.convert("RGBA")
                width, height = img.size
                pixels = img.load()
        except Exception as e:
            raise VectorizationError(f"Failed to load image: {e}")

        colors = {}
        for y in range(height):
            for x in range(width):
                r, g, b, a = pixels[x, y]
                if a == 0:
                    continue
                color_key = (r, g, b, a)
                colors.setdefault(color_key, []).append((x, y))

        rects_by_color = {}
        for color, coords in colors.items():
            y_spans = {}
            for x, y in coords:
                y_spans.setdefault(y, []).append(x)

            for y in y_spans:
                xs = sorted(y_spans[y])
                runs = []
                if not xs:
                    continue
                run_start = xs[0]
                prev_x = xs[0]
                for x in xs[1:]:
                    if x == prev_x + 1:
                        prev_x = x
                    else:
                        runs.append((run_start, prev_x))
                        run_start = x
                        prev_x = x
                runs.append((run_start, prev_x))
                y_spans[y] = runs

            merged_rects = []
            active_runs = {}
            for y in sorted(y_spans.keys()):
                current_runs = y_spans[y]
                next_active_runs = {}
                for run_start, run_end in current_runs:
                    run_key = (run_start, run_end)
                    if run_key in active_runs and active_runs[run_key][1] == y - 1:
                        y_start, _ = active_runs[run_key]
                        next_active_runs[run_key] = (y_start, y)
                        del active_runs[run_key]
                    else:
                        next_active_runs[run_key] = (y, y)

                for run_key, (y_start, y_end) in active_runs.items():
                    merged_rects.append((run_key[0], y_start, run_key[1] - run_key[0] + 1, y_end - y_start + 1))
                active_runs = next_active_runs

            for run_key, (y_start, y_end) in active_runs.items():
                merged_rects.append((run_key[0], y_start, run_key[1] - run_key[0] + 1, y_end - y_start + 1))

            rects_by_color[color] = merged_rects

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" shape-rendering="crispEdges">\n')
                for color, rects in rects_by_color.items():
                    r, g, b, a = color
                    fill_str = f"rgb({r},{g},{b})"
                    opacity_str = f' fill-opacity="{a/255:.3f}"' if a < 255 else ""
                    f.write(f'  <g fill="{fill_str}"{opacity_str}>\n')
                    for x, y, w, h in rects:
                        f.write(f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" />\n')
                    f.write('  </g>\n')
                f.write('</svg>\n')
        except Exception as e:
            raise VectorizationError(f"Failed to write SVG: {e}")

class TraceConverter:
    @staticmethod
    def convert(input_path: str, output_path: str, **kwargs) -> None:
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        colormode = kwargs.get("colormode", "color")
        hierarchical = kwargs.get("hierarchical", "stacked")
        mode = kwargs.get("mode", "spline")
        filter_speckle = kwargs.get("filter_speckle", 2)
        color_precision = kwargs.get("color_precision", 8)
        corner_threshold = kwargs.get("corner_threshold", 60)
        length_threshold = kwargs.get("length_threshold", 4.0)
        max_iterations = kwargs.get("max_iterations", 10)
        splice_threshold = kwargs.get("splice_threshold", 45)
        path_precision = kwargs.get("path_precision", 8)

        try:
            vtracer.convert_image_to_svg_py(
                input_path,
                output_path,
                colormode=colormode,
                hierarchical=hierarchical,
                mode=mode,
                filter_speckle=filter_speckle,
                color_precision=color_precision,
                corner_threshold=corner_threshold,
                length_threshold=length_threshold,
                max_iterations=max_iterations,
                splice_threshold=splice_threshold,
                path_precision=path_precision
            )
        except Exception as e:
            raise VectorizationError(f"VTracer execution failed: {e}")
