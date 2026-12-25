"""Tests for the ble_nus on_line trigger."""

from collections.abc import Generator
import logging
from typing import Any

import pytest

from esphome import config_validation as cv
from esphome.components.ble_nus import (
    CONF_ON_LINE,
    LINE_RX_BUFFER_SIZE,
    _final_validate,
    validate_rx_buffer,
)
from esphome.components.const import CONF_ON_NUMERIC_COMPARISON_REQUEST
from esphome.components.zephyr_ble_server import DOMAIN as SERVER_DOMAIN
from esphome.const import CONF_LOGS, CONF_RX_BUFFER_SIZE, CONF_TYPE
import esphome.final_validate as fv


@pytest.fixture
def full_config() -> Generator[dict[str, Any]]:
    """The full configuration as final validation sees it."""
    full: dict[str, Any] = {}
    token = fv.full_config.set(full)
    yield full
    fv.full_config.reset(token)


def test_on_line_reserves_a_receive_buffer() -> None:
    config = validate_rx_buffer({CONF_TYPE: CONF_LOGS, CONF_ON_LINE: {}})
    assert config[CONF_RX_BUFFER_SIZE] == LINE_RX_BUFFER_SIZE


def test_logs_alone_receive_nothing() -> None:
    assert CONF_RX_BUFFER_SIZE not in validate_rx_buffer({CONF_TYPE: CONF_LOGS})


def test_on_line_is_rejected_for_a_uart() -> None:
    with pytest.raises(cv.Invalid, match="on_line needs 'type: logs'"):
        validate_rx_buffer({CONF_TYPE: "uart", CONF_ON_LINE: {}})


@pytest.mark.parametrize(
    ("server", "config", "warns"),
    [
        ({}, {CONF_ON_LINE: {}}, True),
        (None, {CONF_ON_LINE: {}}, True),
        ({CONF_ON_NUMERIC_COMPARISON_REQUEST: [{}]}, {CONF_ON_LINE: {}}, False),
        ({}, {}, False),
    ],
)
def test_warns_about_commands_without_pairing(
    full_config: dict[str, Any],
    caplog: pytest.LogCaptureFixture,
    server: dict[str, Any] | None,
    config: dict[str, Any],
    warns: bool,
) -> None:
    full_config[SERVER_DOMAIN] = server
    with caplog.at_level(logging.WARNING):
        _final_validate(config)
    assert ("without pairing" in caplog.text) is warns
