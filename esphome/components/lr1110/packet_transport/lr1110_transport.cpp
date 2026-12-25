#include "lr1110_transport.h"

namespace esphome::lr1110 {

void LR1110Transport::setup() {
  PacketTransport::setup();
  if (this->is_failed())
    return;
#ifdef ESPHOME_LR1110_PACKET_CALLBACK_COUNT
  this->parent_->add_packet_callback(bind_method<&LR1110Transport::on_packet_>(this));
#endif
}

}  // namespace esphome::lr1110
