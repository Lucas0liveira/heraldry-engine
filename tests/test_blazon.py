import pytest

from engine.blazon import ORDINARIES, TINCTURES, Arms, BlazonError, Ordinary, parse


@pytest.mark.parametrize("tincture", TINCTURES)
def test_plain_field(tincture):
    assert parse(tincture.capitalize()) == Arms(tincture)


@pytest.mark.parametrize("ordinary", ORDINARIES)
def test_each_ordinary(ordinary):
    assert parse(f"Azure, a {ordinary} Or") == Arms("azure", Ordinary(ordinary, "or"))


def test_target_example():
    assert parse("Gules, a chevron Argent") == Arms("gules", Ordinary("chevron", "argent"))


@pytest.mark.parametrize("text", [
    "gules, a chevron argent",
    "GULES, A CHEVRON ARGENT",
    "  Gules ,a   chevron Argent.  ",
    "Gules, an chevron Argent",
])
def test_case_spacing_and_full_stop(text):
    assert parse(text) == Arms("gules", Ordinary("chevron", "argent"))


def test_rule_of_tincture_is_not_enforced_yet():
    # metal on metal is bad heraldry but is not checked yet
    assert parse("Or, a bend Argent") == Arms("or", Ordinary("bend", "argent"))


def test_to_dict():
    assert parse("Vert, a cross Sable").to_dict() == {
        "field": "vert", "ordinary": {"kind": "cross", "tincture": "sable"}}
    assert parse("Vert").to_dict() == {"field": "vert", "ordinary": None}


@pytest.mark.parametrize("text,position,fragment", [
    ("", 0, "empty"),
    ("   ", 0, "empty"),
    ("Blue", 0, "Unknown tincture 'Blue'"),
    ("Azure a bend Or", 6, "Expected a comma"),
    ("Azure,", 6, "Expected an ordinary"),
    ("Azure, bend Or", 7, "Expected 'a' or 'an' before 'bend'"),
    ("Azure, the bend Or", 7, "Expected 'a' or 'an'"),
    ("Azure, a lion Or", 9, "Unknown or unsupported ordinary 'lion'"),
    ("Azure, a", 8, "Expected an ordinary after 'a'"),
    ("Azure, a bend", 13, "Expected a tincture for the bend"),
    ("Azure, a bend Pink", 14, "Unknown tincture 'Pink' for the bend"),
    ("Azure, a bend Or, a fess Gules", 16, "Unexpected ','"),
    ("Per pale Azure and Or", 0, "field divisions"),
    ("Quarterly", 0, "quartering is not supported"),
    ("Azure, a bend Or!", 16, "Unexpected '!'"),
])
def test_invalid_blazon_has_clear_error(text, position, fragment):
    with pytest.raises(BlazonError) as exc:
        parse(text)
    assert fragment in exc.value.message
    assert exc.value.position == position
    assert f"at character {position + 1}" in str(exc.value)
