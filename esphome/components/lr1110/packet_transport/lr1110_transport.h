#pragma once

#include "esphome/components/lr1110/lr1110.h"
#include "esphome/components/packet_transport/packet_transport.h"
#include "esphome/core/component.h"
#include <vector>

namespace esphome::lr1110 {

class LR1110Transport final : public packet_transport::PacketTransport, public Parented<LR1110> {
 public:
  void setup() override;
  float get_setup_priority() const override { return setup_priority::AFTER_WIFI; }

 protected:
  void on_packet_(ByteView packet, float rssi, float snr) { this->process_(packet); }
  void send_packet(const std::vector<uint8_t> &buf) const override { this->parent_->transmit_packet(buf); }
  size_t get_max_packet_size() override { return LR1110_MAX_PACKET_SIZE; }
};

}  // namespace esphome::lr1110
