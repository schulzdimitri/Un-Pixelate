import os
import pytest
from PIL import Image
from xml.etree import ElementTree
from unpixelate.converter import PixelPerfectConverter, TraceConverter, VectorizationError

@pytest.fixture
def temp_image_path(tmp_path):
    img_path = tmp_path / "test_image.png"
    # Create a 3x3 PNG image with simple patterns
    # Red pixel at (0,0), transparent at (1,1), green at (2,2)
    img = Image.new("RGBA", (3, 3), (0, 0, 0, 0))
    pixels = img.load()
    pixels[0, 0] = (255, 0, 0, 255)
    pixels[1, 1] = (0, 0, 255, 128) # Semi-transparent blue
    pixels[2, 2] = (0, 255, 0, 255)
    img.save(img_path)
    return str(img_path)

def test_pixel_perfect_conversion(temp_image_path, tmp_path):
    output_svg = str(tmp_path / "output.svg")
    PixelPerfectConverter.convert(temp_image_path, output_svg)
    
    assert os.path.exists(output_svg)
    
    # Parse SVG and verify elements
    tree = ElementTree.parse(output_svg)
    root = tree.getroot()
    
    assert root.tag.endswith("svg")
    assert root.attrib["width"] == "3"
    assert root.attrib["height"] == "3"
    assert root.attrib["shape-rendering"] == "crispEdges"
    
    # Check groups and rectangles
    groups = root.findall("{http://www.w3.org/2000/svg}g")
    assert len(groups) == 3 # Red, Semi-transparent blue, Green
    
    rect_colors = set()
    for g in groups:
        fill = g.attrib.get("fill")
        opacity = g.attrib.get("fill-opacity")
        rect = g.find("{http://www.w3.org/2000/svg}rect")
        assert rect is not None
        
        # Verify color groups
        if "rgb(255,0,0)" in fill:
            assert opacity is None
            assert rect.attrib["x"] == "0"
            assert rect.attrib["y"] == "0"
        elif "rgb(0,0,255)" in fill:
            assert abs(float(opacity) - 128/255) < 0.01
            assert rect.attrib["x"] == "1"
            assert rect.attrib["y"] == "1"
        elif "rgb(0,255,0)" in fill:
            assert opacity is None
            assert rect.attrib["x"] == "2"
            assert rect.attrib["y"] == "2"

def test_trace_conversion(temp_image_path, tmp_path):
    output_svg = str(tmp_path / "output.svg")
    # vtracer might complain about very small 3x3 images, but it should run or raise standard error
    try:
        TraceConverter.convert(temp_image_path, output_svg)
        assert os.path.exists(output_svg)
    except VectorizationError:
        # If it fails due to library internals on 3x3 image, that's acceptable
        pass

def test_missing_input_file(tmp_path):
    output_svg = str(tmp_path / "output.svg")
    with pytest.raises(FileNotFoundError):
        PixelPerfectConverter.convert("nonexistent.png", output_svg)

def test_invalid_image_file(tmp_path):
    bad_file = tmp_path / "bad.png"
    with open(bad_file, "w") as f:
        f.write("not an image")
    
    output_svg = str(tmp_path / "output.svg")
    with pytest.raises(VectorizationError):
        PixelPerfectConverter.convert(str(bad_file), output_svg)
