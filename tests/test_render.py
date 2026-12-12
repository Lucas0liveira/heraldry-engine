import xml.etree.ElementTree as ET

import pytest

from engine.blazon import ORDINARIES, parse
from engine.render import TINCTURE_COLORS, render_svg

SVG_NS = "{http://www.w3.org/2000/svg}"


def parse_svg(text):
    root = ET.fromstring(text)  # raises if the XML is not well formed
    assert root.tag == f"{SVG_NS}svg"
    return root


def test_plain_field_is_valid_svg():
    root = parse_svg(render_svg(parse("Azure")))
    fills = [e.get("fill") for e in root.iter()]
    assert TINCTURE_COLORS["azure"] in fills
    assert root.find(f"{SVG_NS}defs/{SVG_NS}clipPath") is not None


@pytest.mark.parametrize("ordinary", ORDINARIES)
def test_each_ordinary_renders_valid_svg_in_its_tincture(ordinary):
    root = parse_svg(render_svg(parse(f"Sable, a {ordinary} Or")))
    colours = {e.get("fill") for e in root.iter()} | {e.get("stroke") for e in root.iter()}
    assert TINCTURE_COLORS["sable"] in colours
    assert TINCTURE_COLORS["or"] in colours
    # the ordinary is drawn inside the shield clip
    group = root.find(f"{SVG_NS}g")
    assert group.get("clip-path") == "url(#heraldry-shield-clip)"
    assert len(list(group)) >= 2


def test_gules_a_chevron_argent():
    root = parse_svg(render_svg(parse("Gules, a chevron Argent")))
    group = root.find(f"{SVG_NS}g")
    field, chevron = list(group)
    assert field.get("fill") == TINCTURE_COLORS["gules"]
    assert chevron.tag == f"{SVG_NS}polyline"
    assert chevron.get("stroke") == TINCTURE_COLORS["argent"]


def test_size_parameter():
    root = parse_svg(render_svg(parse("Vert"), size=120))
    assert root.get("width") == "120"
