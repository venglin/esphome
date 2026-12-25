"""Tests for the LoRa timing the LR1110 code generation works out."""

import pytest

from esphome.components.lr1110 import airtime_ms, low_data_rate


@pytest.mark.parametrize(
    ("spreading_factor", "bandwidth", "expected"),
    [(7, 125000, False), (10, 125000, False), (11, 125000, True), (10, 62500, True)],
)
def test_low_data_rate(spreading_factor: int, bandwidth: int, expected: bool) -> None:
    """Symbols of 16 ms and longer turn the setting on."""
    assert low_data_rate(spreading_factor, bandwidth) is expected


@pytest.mark.parametrize(
    ("spreading_factor", "length", "expected"),
    # Values of Semtech's LoRa calculator: 125 kHz, 4/5, 8 symbol preamble, CRC on
    [(7, 10, 41.216), (7, 255, 399.616), (12, 51, 2465.792)],
)
def test_airtime(spreading_factor: int, length: int, expected: float) -> None:
    config = {
        "spreading_factor": spreading_factor,
        "bandwidth": "125_0kHz",
        "coding_rate": "CR_4_5",
        "preamble_size": 8,
        "crc_enable": True,
    }
    assert airtime_ms(config, length) == pytest.approx(expected)
