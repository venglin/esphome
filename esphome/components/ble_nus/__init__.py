import logging

from esphome import automation
import esphome.codegen as cg
from esphome.components.logger import request_log_listener
from esphome.components.uart import (
    UARTComponent,
    debug_to_code,
    mark_unclocked,
    maybe_empty_debug,
    uart_ns,
)
from esphome.components.zephyr import zephyr_add_prj_conf
from esphome.components.zephyr_ble_server import (
    pairing_configured,
    request_ble_l2cap_mtu,
)
import esphome.config_validation as cv
from esphome.const import (
    CONF_DEBUG,
    CONF_ID,
    CONF_LOGS,
    CONF_RX_BUFFER_SIZE,
    CONF_TX_BUFFER_SIZE,
    CONF_TYPE,
)
from esphome.core import CORE
import esphome.final_validate as fv
from esphome.types import ConfigType

_LOGGER = logging.getLogger(__name__)

AUTO_LOAD = ["zephyr_ble_server", "uart"]
CODEOWNERS = ["@tomaszduda23"]
DOMAIN = "ble_nus"

ble_nus_ns = cg.esphome_ns.namespace("ble_nus")
BLENUS = ble_nus_ns.class_("BLENUS", cg.Component, UARTComponent)

CONF_ON_LINE = "on_line"
CONF_UART = "uart"

# Holds the lines that arrive between two passes of the main loop
LINE_RX_BUFFER_SIZE = 256


def validate_rx_buffer(config: ConfigType) -> ConfigType:
    config = config.copy()
    if config[CONF_TYPE] == CONF_LOGS:
        if CONF_RX_BUFFER_SIZE in config:
            raise cv.Invalid("logs does not support rx_buffer_size")
        if CONF_ON_LINE in config:
            config[CONF_RX_BUFFER_SIZE] = LINE_RX_BUFFER_SIZE
        return config
    if CONF_ON_LINE in config:
        raise cv.Invalid(
            "on_line needs 'type: logs'; with 'type: uart' the received data goes to the UART",
            path=[CONF_ON_LINE],
        )
    if CONF_RX_BUFFER_SIZE not in config:
        config[CONF_RX_BUFFER_SIZE] = 512
    return config


CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.All(cv.declare_id(BLENUS), mark_unclocked),
            cv.Optional(CONF_TYPE, default=CONF_LOGS): cv.one_of(
                *[CONF_LOGS, CONF_UART], lower=True
            ),
            cv.Optional(CONF_TX_BUFFER_SIZE, default=512): cv.All(
                cv.validate_bytes, cv.int_range(min=160, max=8192)
            ),
            cv.Optional(CONF_RX_BUFFER_SIZE): cv.All(
                cv.validate_bytes, cv.int_range(min=160, max=8192)
            ),
            cv.Optional(CONF_DEBUG): maybe_empty_debug,
            cv.Optional(CONF_ON_LINE): automation.validate_automation(single=True),
        }
    ).extend(cv.COMPONENT_SCHEMA),
    cv.only_with_framework("zephyr"),
    validate_rx_buffer,
)


def _final_validate(config: ConfigType) -> None:
    if CONF_ON_LINE in config and not pairing_configured(fv.full_config.get()):
        _LOGGER.warning(
            "ble_nus 'on_line' without pairing accepts lines from any nearby device; "
            "add 'on_numeric_comparison_request' to 'zephyr_ble_server' to require pairing"
        )


FINAL_VALIDATE_SCHEMA = _final_validate


async def to_code(config: ConfigType) -> None:
    var = cg.new_Pvariable(config[CONF_ID])
    zephyr_add_prj_conf("BT_NUS", True)
    zephyr_add_prj_conf("RING_BUFFER", True)
    request_ble_l2cap_mtu(247)  # DLE sweet spot: one NUS frame per LL PDU
    expose_log = config[CONF_TYPE] == CONF_LOGS
    cg.add(var.set_expose_log(expose_log))
    if expose_log:
        request_log_listener()  # Request a log listener slot for BLE NUS log streaming
    await cg.register_component(var, config)
    cg.add_define("ESPHOME_BLE_NUS_TX_RING_BUFFER_SIZE", config[CONF_TX_BUFFER_SIZE])
    if CONF_RX_BUFFER_SIZE in config:
        cg.add_define(
            "ESPHOME_BLE_NUS_RX_RING_BUFFER_SIZE", config[CONF_RX_BUFFER_SIZE]
        )
    if (on_line := config.get(CONF_ON_LINE)) is not None:
        cg.add_define("USE_BLE_NUS_LINE_TRIGGER")
        cg.add_define("USE_LINE_READER")
        if pairing_configured(CORE.config):
            # Covers the whole service: the logs then need pairing too
            zephyr_add_prj_conf("BT_NUS_AUTHEN", True)
        args = [(cg.StringRef, "x")]
        cg.add(
            var.set_on_line(
                await automation.build_trigger_callback(args, on_line, params=args)
            )
        )
    if CONF_DEBUG in config:
        cg.add_global(uart_ns.using)
        await debug_to_code(config[CONF_DEBUG], var)
