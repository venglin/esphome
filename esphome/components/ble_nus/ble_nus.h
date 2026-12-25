#pragma once
#ifdef USE_ZEPHYR
#include "esphome/core/defines.h"
#include "esphome/core/component.h"
#ifdef USE_BLE_NUS_LINE_TRIGGER
#include "esphome/core/line_reader.h"
#include "esphome/core/string_ref.h"
#endif
#include "esphome/components/uart/uart_component.h"
#ifdef USE_LOGGER
#include "esphome/components/logger/logger.h"
#endif
#include <shell/shell_bt_nus.h>
#include <atomic>

namespace esphome::ble_nus {

class BLENUS final : public uart::UARTComponent, public Component {
  enum TxStatus {
    TX_DISABLED,
    TX_ENABLED,
    TX_BUSY,
  };

 public:
  void setup() override;
  void dump_config() override;
  void loop() override;
  void write_array(const uint8_t *data, size_t len) override;
  bool peek_byte(uint8_t *data) override;
  bool read_array(uint8_t *data, size_t len) override;
  size_t available() override;
  uart::UARTFlushResult flush() override;
  // No-op: BLE has no line settings to apply
  void load_settings(bool dump_config) override {}
  using uart::UARTComponent::load_settings;
  void check_logger_conflict() override {}
#ifdef USE_BLE_NUS_LINE_TRIGGER
  using LineCallback = void (*)(const StringRef &);
  /// Called in the main loop with each line received, without its line end
  void set_on_line(LineCallback callback) { this->on_line_ = callback; }
#endif
  void set_expose_log(bool expose_log) { this->expose_log_ = expose_log; }
#ifdef USE_LOGGER
  void on_log(uint8_t level, const char *tag, const char *message, size_t message_len);
#endif

 protected:
  static void send_enabled_callback(bt_nus_send_status status);
  static void tx_callback(bt_conn *conn);
  static void rx_callback(bt_conn *conn, const uint8_t *data, uint16_t len);
  static void connected(bt_conn *conn, uint8_t err);
  static void disconnected(bt_conn *conn, uint8_t reason);

#ifdef USE_BLE_NUS_LINE_TRIGGER
  static constexpr size_t MAX_LINE = 128;
  void read_lines_();

  LineCallback on_line_{nullptr};
  LineReader<MAX_LINE + 1> line_reader_;
  // Set when a host leaves, so its unfinished line is not joined with the next host's first one
  std::atomic<bool> drop_partial_line_{false};
#endif
  std::atomic<bt_conn *> conn_ = nullptr;
  bool expose_log_ = false;
  atomic_t tx_status_ = ATOMIC_INIT(TX_DISABLED);
  std::atomic<bool> connected_{};
#ifdef ESPHOME_BLE_NUS_RX_RING_BUFFER_SIZE
  // RX buffer for peek functionality
  uint8_t peek_buffer_{0};
  bool has_peek_{false};
#endif
};

}  // namespace esphome::ble_nus
#endif
