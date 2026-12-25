import esphome.codegen as cg
from esphome.components import i2c
from esphome.components.const import CONF_ACCELEROMETER_ODR, CONF_ACCELEROMETER_RANGE
from esphome.components.motion import motion_schema, new_motion_component
import esphome.config_validation as cv
from esphome.types import ConfigType

from . import QMA6100PComponent

# Name: (register value, range in g)
RANGES = {
    "2G": (0x01, 2),
    "4G": (0x02, 4),
    "8G": (0x04, 8),
    "16G": (0x08, 16),
    "32G": (0x0F, 32),
}
# Register values for the 51.2 kHz clock the driver selects
DATA_RATES = {
    "12_5HZ": 0x07,
    "25HZ": 0x06,
    "50HZ": 0x05,
    "100HZ": 0x00,
    "200HZ": 0x01,
    "400HZ": 0x02,
}

CONFIG_SCHEMA = (
    motion_schema(QMA6100PComponent, has_accel=True, has_gyro=False)
    .extend(
        {
            cv.Optional(CONF_ACCELEROMETER_RANGE, default="2G"): cv.one_of(
                *RANGES, upper=True
            ),
            cv.Optional(CONF_ACCELEROMETER_ODR, default="100HZ"): cv.one_of(
                *DATA_RATES, upper=True
            ),
        }
    )
    .extend(i2c.i2c_device_schema(0x12))
)


async def to_code(config: ConfigType) -> None:
    var = await new_motion_component(config)
    await i2c.register_i2c_device(var, config)
    cg.add(var.set_range(*RANGES[config[CONF_ACCELEROMETER_RANGE]]))
    cg.add(var.set_data_rate(DATA_RATES[config[CONF_ACCELEROMETER_ODR]]))
