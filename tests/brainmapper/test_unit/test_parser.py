from types import SimpleNamespace

import brainreg.core.main
import pytest

from brainglobe_workflows.brainmapper import main as brainmapper_main
from brainglobe_workflows.brainmapper import prep
from brainglobe_workflows.brainmapper.parser import brainmapper_parser

REQUIRED_ARGS = [
    "-s",
    "signal",
    "-b",
    "background",
    "-o",
    "output",
    "-v",
    "5",
    "2",
    "2",
    "--orientation",
    "asr",
]


def parse(extra_args=()):
    return brainmapper_parser().parse_args([*REQUIRED_ARGS, *extra_args])


def test_registration_options_defaults():
    args = parse()

    assert args.save_original_orientation is False
    assert args.brain_geometry == "full"


def test_save_original_orientation_flag():
    args = parse(["--save-original-orientation"])

    assert args.save_original_orientation is True


@pytest.mark.parametrize("flag", ["--brain-geometry", "--brain_geometry"])
@pytest.mark.parametrize("geometry", ["hemisphere_l", "hemisphere_r"])
def test_brain_geometry_flag(flag, geometry):
    args = parse([flag, geometry])

    assert args.brain_geometry == geometry


def test_brain_geometry_rejects_unknown_value():
    with pytest.raises(SystemExit):
        parse(["--brain-geometry", "quarter"])


def test_main_passes_registration_options_to_brainreg(monkeypatch):
    args = parse(
        ["--save-original-orientation", "--brain-geometry", "hemisphere_l"]
    )
    args.target_brain_path = "background"
    args.brainreg_paths = object()
    args.signal_ch_ids = [0]
    what_to_run = SimpleNamespace(register=True)
    arg_groups = {"NiftyReg registration backend options": object()}

    monkeypatch.setattr(
        prep,
        "prep_brainmapper_general",
        lambda: (args, arg_groups, what_to_run, None),
    )
    monkeypatch.setattr(prep, "prep_registration", lambda a: (a, None))
    monkeypatch.setattr(brainmapper_main, "run_all", lambda *a: None)

    calls = []
    monkeypatch.setattr(
        brainreg.core.main,
        "main",
        lambda *a, **kwargs: calls.append(kwargs),
    )

    brainmapper_main.main()

    assert len(calls) == 1
    assert calls[0]["save_original_orientation"] is True
    assert calls[0]["brain_geometry"] == "hemisphere_l"
