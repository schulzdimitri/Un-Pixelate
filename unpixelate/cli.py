import argparse
import sys
from unpixelate.converter import PixelPerfectConverter, TraceConverter, VectorizationError

def main() -> None:
    parser = argparse.ArgumentParser(description="Convert PNG images to SVG with high fidelity.")
    parser.add_argument("input", help="Path to input PNG image")
    parser.add_argument("output", help="Path to save output SVG")
    parser.add_argument(
        "--engine",
        choices=["pixel", "trace"],
        default="pixel",
        help="Conversion engine: 'pixel' for 100%% pixel-perfect fidelity, 'trace' for vector tracing (default: pixel)"
    )
    parser.add_argument("--colormode", choices=["color", "binary"], default="color", help="[trace] Color mode (default: color)")
    parser.add_argument("--hierarchical", choices=["stacked", "cutout"], default="stacked", help="[trace] Hierarchical mode (default: stacked)")
    parser.add_argument("--mode", choices=["spline", "polygon", "none"], default="spline", help="[trace] Curve fitting mode (default: spline)")
    parser.add_argument("--filter-speckle", type=int, default=2, help="[trace] Speckle filter size (default: 2)")
    parser.add_argument("--color-precision", type=int, default=8, help="[trace] Color precision (default: 8)")
    parser.add_argument("--corner-threshold", type=int, default=60, help="[trace] Corner threshold (default: 60)")
    parser.add_argument("--length-threshold", type=float, default=4.0, help="[trace] Length threshold (default: 4.0)")
    parser.add_argument("--max-iterations", type=int, default=10, help="[trace] Max iterations for spline fitting (default: 10)")
    parser.add_argument("--splice-threshold", type=int, default=45, help="[trace] Splice threshold (default: 45)")
    parser.add_argument("--path-precision", type=int, default=8, help="[trace] Decimal precision of paths (default: 8)")

    args = parser.parse_args()

    try:
        if args.engine == "pixel":
            PixelPerfectConverter.convert(args.input, args.output)
        else:
            TraceConverter.convert(
                args.input,
                args.output,
                colormode=args.colormode,
                hierarchical=args.hierarchical,
                mode=args.mode,
                filter_speckle=args.filter_speckle,
                color_precision=args.color_precision,
                corner_threshold=args.corner_threshold,
                length_threshold=args.length_threshold,
                max_iterations=args.max_iterations,
                splice_threshold=args.splice_threshold,
                path_precision=args.path_precision
            )
        print(f"Successfully converted '{args.input}' to '{args.output}' using '{args.engine}' engine.")
    except (FileNotFoundError, VectorizationError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
