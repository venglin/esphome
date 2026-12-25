#pragma once

#include "esphome/components/i2c/i2c.h"
#include "esphome/components/motion/motion_component.h"

namespace esphome::qma6100p {

class QMA6100PComponent final : public motion::MotionComponent, public i2c::I2CDevice {
 public:
  void setup() override;
  void dump_config() override;
  void on_powerdown() override;

  void set_range(uint8_t register_value, uint8_t range_g) {
    this->range_register_ = register_value;
    this->range_g_ = range_g;
  }
  void set_data_rate(uint8_t register_value) { this->data_rate_register_ = register_value; }

 protected:
  bool update_data(motion::MotionData &data) override;
  bool configure_();

  uint8_t range_register_{0};
  uint8_t range_g_{0};
  uint8_t data_rate_register_{0};
};

}  // namespace esphome::qma6100p
