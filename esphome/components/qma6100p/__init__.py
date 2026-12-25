import esphome.codegen as cg
from esphome.components import i2c
from esphome.components.motion import MotionComponent

CODEOWNERS = ["@venglin"]
DEPENDENCIES = ["i2c", "motion"]
DOMAIN = "qma6100p"

qma6100p_ns = cg.esphome_ns.namespace("qma6100p")
QMA6100PComponent = qma6100p_ns.class_(
    "QMA6100PComponent", MotionComponent, i2c.I2CDevice
)

CONFIG_SCHEMA = {}
