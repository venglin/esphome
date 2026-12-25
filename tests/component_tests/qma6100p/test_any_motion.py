"""Tests for the qma6100p any_motion threshold."""

import pytest

from esphome import config_validation as cv
from esphome.components.const import CONF_ACCELEROMETER_RANGE
from esphome.components.qma6100p.motion import (
    CONF_ANY_MOTION,
    _threshold_steps,
    _validate_threshold,
)
from esphome.const import CONF_THRESHOLD
from esphome.types import ConfigType


def _config(accelerometer_range: str, threshold: float) -> ConfigType:
    return {
        CONF_ACCELEROMETER_RANGE: accelerometer_range,
        CONF_ANY_MOTION: {CONF_THRESHOLD: threshold},
    }


@pytest.mark.parametrize(
    ("accelerometer_range", "threshold", "steps"),
    [
        ("2G", 0.1, 26),
        ("2G", 0.996, 255),
        ("4G", 0.1, 13),
        ("32G", 0.1, 2),
    ],
)
def test_threshold_steps(
    accelerometer_range: str, threshold: float, steps: int
) -> None:
    config = _config(accelerometer_range, threshold)
    assert _validate_threshold(config) is config
    assert _threshold_steps(config) == steps


@pytest.mark.parametrize(
    ("accelerometer_range", "threshold", "message"),
    [
        ("2G", 0.0, "between 0.003906g and 0.9961g"),
        ("2G", 1.0, "between 0.003906g and 0.9961g"),
        ("32G", 0.02, "between 0.0625g and 15.94g"),
    ],
)
def test_threshold_out_of_range(
    accelerometer_range: str, threshold: float, message: str
) -> None:
    with pytest.raises(cv.Invalid, match=message):
        _validate_threshold(_config(accelerometer_range, threshold))


def test_without_any_motion() -> None:
    config = {CONF_ACCELEROMETER_RANGE: "2G"}
    assert _validate_threshold(config) is config
