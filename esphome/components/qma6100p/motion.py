from esphome import automation, pins
import esphome.codegen as cg
from esphome.components import i2c
from esphome.components.const import CONF_ACCELEROMETER_ODR, CONF_ACCELEROMETER_RANGE
from esphome.components.motion import (
    ACCELERATION_G,
    motion_schema,
    new_motion_component,
)
import esphome.config_validation as cv
from esphome.const import CONF_INTERRUPT_PIN, CONF_THRESHOLD
from esphome.types import ConfigType

from . import QMA6100PComponent

CONF_ANY_MOTION = "any_motion"
CONF_ON_MOTION = "on_motion"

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

# The threshold register counts in steps of 16 of the 16384 levels that cover the range in both directions
THRESHOLD_STEPS_PER_RANGE = 512
MAX_THRESHOLD_STEPS = 255


def _threshold_steps(config: ConfigType) -> int:
    range_g = RANGES[config[CONF_ACCELEROMETER_RANGE]][1]
    return round(
        config[CONF_ANY_MOTION][CONF_THRESHOLD] * THRESHOLD_STEPS_PER_RANGE / range_g
    )


def _validate_threshold(config: ConfigType) -> ConfigType:
    if (
        CONF_ANY_MOTION in config
        and not 1 <= _threshold_steps(config) <= MAX_THRESHOLD_STEPS
    ):
        step = RANGES[config[CONF_ACCELEROMETER_RANGE]][1] / THRESHOLD_STEPS_PER_RANGE
        raise cv.Invalid(
            f"With {CONF_ACCELEROMETER_RANGE} {config[CONF_ACCELEROMETER_RANGE]} the threshold must be "
            f"between {step:.4g}g and {step * MAX_THRESHOLD_STEPS:.4g}g",
            path=[CONF_ANY_MOTION, CONF_THRESHOLD],
        )
    return config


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
            cv.Optional(CONF_ANY_MOTION): cv.Schema(
                {
                    cv.Optional(CONF_THRESHOLD, default="0.1g"): ACCELERATION_G,
                    cv.Optional(
                        CONF_INTERRUPT_PIN
                    ): pins.internal_gpio_input_pin_schema,
                    cv.Required(CONF_ON_MOTION): automation.validate_automation({}),
                }
            ),
        }
    )
    .extend(i2c.i2c_device_schema(0x12))
    .add_extra(_validate_threshold)
)


async def to_code(config: ConfigType) -> None:
    var = await new_motion_component(config)
    await i2c.register_i2c_device(var, config)
    cg.add(var.set_range(*RANGES[config[CONF_ACCELEROMETER_RANGE]]))
    cg.add(var.set_data_rate(DATA_RATES[config[CONF_ACCELEROMETER_ODR]]))

    if (any_motion := config.get(CONF_ANY_MOTION)) is not None:
        cg.add_define("USE_QMA6100P_ANY_MOTION")
        cg.add(var.set_motion_threshold(_threshold_steps(config)))
        await cg.add_pin(var.set_interrupt_pin, any_motion.get(CONF_INTERRUPT_PIN))
        for conf in any_motion[CONF_ON_MOTION]:
            await automation.build_callback_automation(
                var, "add_on_motion_callback", [], conf
            )
