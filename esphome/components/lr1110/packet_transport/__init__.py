import esphome.codegen as cg
from esphome.components.packet_transport import (
    PacketTransport,
    new_packet_transport,
    transport_schema,
)
import esphome.config_validation as cv
from esphome.cpp_types import PollingComponent
from esphome.types import ConfigType

from .. import CONF_LR1110_ID, LR1110, lr1110_ns, request_packet_listener

LR1110Transport = lr1110_ns.class_("LR1110Transport", PacketTransport, PollingComponent)

CONFIG_SCHEMA = transport_schema(LR1110Transport).extend(
    {cv.GenerateID(CONF_LR1110_ID): cv.use_id(LR1110)}
)


async def to_code(config: ConfigType) -> None:
    var, _ = await new_packet_transport(config)
    await cg.register_parented(var, config[CONF_LR1110_ID])
    request_packet_listener()
