#include "qma6100p.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"

namespace esphome::qma6100p {

ESPHOME_LOG_TAG(TAG, "qma6100p");

static constexpr uint8_t REG_CHIP_ID = 0x00;
static constexpr uint8_t REG_DATA = 0x01;
static constexpr uint8_t REG_RANGE = 0x0F;
static constexpr uint8_t REG_DATA_RATE = 0x10;
static constexpr uint8_t REG_POWER = 0x11;
static constexpr uint8_t REG_RESET = 0x36;
static constexpr uint8_t REG_ANALOG_TEST0 = 0x4A;
static constexpr uint8_t REG_ANALOG_FRONT_END = 0x56;
static constexpr uint8_t REG_ANALOG_TEST1 = 0x5F;

// The low four bits differ between chips
static constexpr uint8_t CHIP_ID = 0x90;
static constexpr uint8_t CHIP_ID_MASK = 0xF0;
static constexpr uint8_t RESET_START = 0xB6;
static constexpr uint8_t RESET_END = 0x00;
static constexpr uint8_t POWER_ACTIVE_51_2_KHZ = 0x84;
static constexpr uint8_t POWER_STANDBY = 0x04;

void QMA6100PComponent::setup() {
  MotionComponent::setup();
  if (!this->check_chip_id(this, REG_CHIP_ID, CHIP_ID, CHIP_ID_MASK))
    return;
  if (!this->configure_())
    this->mark_failed(LOG_STR("Failed to configure sensor"));
}

bool QMA6100PComponent::configure_() {
  if (!this->write_byte(REG_RESET, RESET_START))
    return false;
  delay(5);
  if (!this->write_byte(REG_RESET, RESET_END))
    return false;
  delay(10);
  // The manufacturer's start sequence for the analog part
  if (!this->write_byte(REG_POWER, POWER_ACTIVE_51_2_KHZ) || !this->write_byte(REG_ANALOG_TEST0, 0x20) ||
      !this->write_byte(REG_ANALOG_FRONT_END, 0x01) || !this->write_byte(REG_ANALOG_TEST1, 0x80))
    return false;
  delay(2);
  if (!this->write_byte(REG_ANALOG_TEST1, 0x00))
    return false;
  delay(10);
  return this->write_byte(REG_RANGE, this->range_register_) &&
         this->write_byte(REG_DATA_RATE, this->data_rate_register_);
}

bool QMA6100PComponent::update_data(motion::MotionData &data) {
  int16_t raw[3];
  if (!this->status_comm_result(this->read_bytes_16_le(REG_DATA, raw, 3)))
    return false;
  for (uint8_t i = 0; i != 3; i++) {
    // 14 bits in the upper part; the lowest bit only marks a new sample
    data.acceleration[i] = static_cast<float>(raw[i] & ~0x03) * this->range_g_ / 32768.0f;
  }
  return true;
}

void QMA6100PComponent::on_powerdown() {
  // The sensor keeps its supply when the microcontroller switches off
  if (!this->is_failed())
    this->write_byte(REG_POWER, POWER_STANDBY);
}

void QMA6100PComponent::dump_config() {
  ESP_LOGCONFIG(TAG,
                "QMA6100P:\n"
                "  Range: ±%ug",
                this->range_g_);
  LOG_I2C_DEVICE(this);
  MotionComponent::dump_config();
}

}  // namespace esphome::qma6100p
