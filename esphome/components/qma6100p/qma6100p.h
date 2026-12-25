#pragma once

#include "esphome/components/i2c/i2c.h"
#include "esphome/components/motion/motion_component.h"
#include "esphome/core/defines.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"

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

#ifdef USE_QMA6100P_ANY_MOTION
  void loop() override;
  void set_motion_threshold(uint8_t steps) { this->motion_threshold_ = steps; }
  void set_interrupt_pin(InternalGPIOPin *pin) { this->interrupt_pin_ = pin; }
  /// Called when the acceleration changes by more than the threshold, at most every 500 ms.
  template<typename F> void add_on_motion_callback(F &&callback) {
    this->motion_callback_.add(std::forward<F>(callback));
  }
#endif

 protected:
  bool update_data(motion::MotionData &data) override;
  bool configure_();

#ifdef USE_QMA6100P_ANY_MOTION
  bool configure_any_motion_();
  void check_motion_();

  InternalGPIOPin *interrupt_pin_{nullptr};
  LazyCallbackManager<void()> motion_callback_;
  RateLimiter<500> motion_limiter_;
  uint8_t motion_threshold_{0};  // 0 when this sensor does not use it
#endif
  uint8_t range_register_{0};
  uint8_t range_g_{0};
  uint8_t data_rate_register_{0};
};

}  // namespace esphome::qma6100p
