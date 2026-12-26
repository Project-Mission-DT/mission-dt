from __future__ import annotations

from pathlib import Path

import pytest

from mission_dt.bench.runner import load_trial_function
from mission_dt.bench.spec import (
    SpecError,
    apply_quick,
    load_spec,
    parse_spec,
)

SPECS = Path(__file__).resolve().parents[2] / "experiments" / "specs"


def base_data() -> dict:
    return {
        "experiment": {
            "id": "T1",
            "title": "Test",
            "question": "Does it work?",
            "trial": "pkg.module:function",
        },
        "parameters": {"duration_s": 10.0},
        "factors": {"n": [1, 2], "loss": [0.0, 0.1]},
        "methods": {"names": ["a", "b"]},
        "seeds": {"evaluation": [1, 2, 3], "calibration": [10]},
        "metrics": [
            {"name": "err", "unit": "m", "limit": 5.0},
            {"name": "hits", "better": "higher", "limit_kind": "min"},
        ],
        "comparisons": [{"method_a": "a", "method_b": "b", "metric": "err"}],
        "analysis": {"rules": ["one rule"], "bootstrap_resamples": 500},
        "quick": {
            "parameters": {"duration_s": 1.0},
            "factors": {"n": [1]},
            "seeds": {"evaluation": [1]},
        },
    }


def test_parse_valid_spec() -> None:
    spec = parse_spec(base_data())
    assert spec.id == "T1"
    assert spec.methods == ("a", "b")
    assert spec.evaluation_seeds == (1, 2, 3)
    assert spec.calibration_seeds == (10,)
    assert spec.metric_names == ("err", "hits")
    assert spec.metric("err").limit == 5.0
    assert spec.bootstrap_resamples == 500
    assert spec.rules == ("one rule",)


def test_configurations_are_the_product_in_declaration_order() -> None:
    spec = parse_spec(base_data())
    assert spec.configurations() == [
        {"n": 1, "loss": 0.0},
        {"n": 1, "loss": 0.1},
        {"n": 2, "loss": 0.0},
        {"n": 2, "loss": 0.1},
    ]


def test_trial_parameters_overlay_configuration() -> None:
    spec = parse_spec(base_data())
    params = spec.trial_parameters({"n": 2, "loss": 0.1})
    assert params == {"duration_s": 10.0, "n": 2, "loss": 0.1}


def test_quick_overrides_parameters_factors_and_seeds() -> None:
    spec = parse_spec(apply_quick(base_data()))
    assert spec.parameters["duration_s"] == 1.0
    assert spec.factors["n"] == (1,)
    assert spec.factors["loss"] == (0.0, 0.1)
    assert spec.evaluation_seeds == (1,)


def test_apply_quick_does_not_change_the_input() -> None:
    data = base_data()
    apply_quick(data)
    assert data["parameters"]["duration_s"] == 10.0


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d.pop("experiment"), "missing table"),
        (
            lambda d: d["experiment"].update(trial="no_colon"),
            "module:function",
        ),
        (
            lambda d: d["seeds"].update(calibration=[1]),
            "must differ",
        ),
        (lambda d: d["seeds"].update(evaluation=[]), "evaluation"),
        (lambda d: d["seeds"].update(evaluation=[1, 1]), "unique"),
        (lambda d: d["seeds"].update(evaluation=[-1]), "integers"),
        (
            lambda d: d["metrics"].append({"name": "err"}),
            "metric names must be unique",
        ),
        (
            lambda d: d["metrics"][0].update(better="sideways"),
            "better",
        ),
        (lambda d: d["metrics"][0].update(limit="high"), "number"),
        (lambda d: d["metrics"][0].update(floor=-1.0), "floor"),
        (lambda d: d["metrics"][0].update(floor="1 ms"), "floor"),
        (lambda d: d["metrics"][0].update(floor=True), "floor"),
        (
            lambda d: d["comparisons"][0].update(method_b="z"),
            "unknown method",
        ),
        (
            lambda d: d["comparisons"][0].update(metric="nope"),
            "unknown metric",
        ),
        (
            lambda d: d["comparisons"][0].update(method_b="a"),
            "two different",
        ),
        (lambda d: d["factors"].update(n=[]), "non-empty"),
        (
            lambda d: d["parameters"].update(n=3),
            "both as parameter and factor",
        ),
        (lambda d: d["analysis"].update(confidence=1.5), "confidence"),
        (
            lambda d: d["analysis"].update(bootstrap_resamples=10),
            "bootstrap",
        ),
        (lambda d: d["methods"].update(names=["a", "a"]), "unique"),
    ],
)
def test_invalid_specs_are_rejected(change, message: str) -> None:
    data = base_data()
    change(data)
    with pytest.raises(SpecError, match=message):
        parse_spec(data)


def test_load_spec_reports_bad_toml(tmp_path: Path) -> None:
    bad = tmp_path / "bad.toml"
    bad.write_text("[experiment\nid = 1", encoding="utf-8")
    with pytest.raises(SpecError, match="not valid TOML"):
        load_spec(bad)


def test_load_spec_reports_missing_file(tmp_path: Path) -> None:
    with pytest.raises(SpecError, match="cannot read"):
        load_spec(tmp_path / "absent.toml")


@pytest.mark.parametrize("path", sorted(SPECS.glob("*.toml")), ids=str)
@pytest.mark.parametrize("quick", [False, True])
def test_repository_specs_load(path: Path, quick: bool) -> None:
    spec = load_spec(path, quick=quick)
    assert spec.configurations()
    if spec.id == "MODEL-CHECK":
        pytest.importorskip("pymavlink")
    assert callable(load_trial_function(spec.trial))


def test_metric_floor_defaults_to_zero_and_parses() -> None:
    data = base_data()
    assert parse_spec(data).metrics[0].floor == 0.0
    data["metrics"][0]["floor"] = 0.5
    assert parse_spec(data).metrics[0].floor == 0.5


def test_link_configuration_is_checked_when_the_spec_is_read() -> None:
    data = base_data()
    data["parameters"]["link"] = {"up": {"loss": "bernoulli", "p": 0.1}}
    assert parse_spec(data).parameters["link"]["up"]["p"] == 0.1
    data["factors"]["link.up.p"] = [0.2, 1.5]
    with pytest.raises(SpecError, match=r"link \(configuration .*probability"):
        parse_spec(data)


def test_faults_are_checked_when_the_spec_is_read() -> None:
    data = base_data()
    data["parameters"]["faults"] = [{"vehicle": 0, "kind": "lying"}]
    with pytest.raises(SpecError, match="kind must be one of"):
        parse_spec(data)
