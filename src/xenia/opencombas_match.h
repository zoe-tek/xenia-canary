#pragma once
#include <atomic>
#include <chrono>
#include <cstdint>

namespace xe::oc {
// The preview loads the field map while the matchmaking lobby is still
// rendering the garage. Session state outlives those map requests.
struct MatchState {
  std::atomic<uint32_t> lobby{0};
  std::atomic<int64_t> return_until{0};
  std::atomic<unsigned> delays{0};

  static int64_t Now() {
    return std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count();
  }
  void Reset() {
    lobby = 0;
    return_until = 0;
  }
  void Open(uint32_t handle) {
    return_until = 0;
    lobby = handle;
  }
  void Close(uint32_t handle) {
    lobby.compare_exchange_strong(handle, 0);
  }
  void Returned(int64_t now) {
    delays = 0;
    return_until = now + 1500;
  }
  bool Consume(int64_t now) {
    if (now >= return_until.load() || lobby.load() || delays.load() >= 2)
      return false;
    return delays.fetch_add(1) < 2;
  }
};
inline MatchState match;
}  // namespace xe::oc
