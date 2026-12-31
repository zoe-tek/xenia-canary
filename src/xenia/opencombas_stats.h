#pragma once
#include <atomic>
#include <cstdint>

// One emulator per process. UI reads independent snapshots without touching
// the GPU queue, registry locks or the network thread.
namespace xe::oc {
inline std::atomic<bool> garage_map{false}, garage_native{false};
inline std::atomic<uint64_t> effect_draws{0}, coarse_draws{0};
inline bool RocketEffect(uint64_t ps) {
  return ps == 0x5D26790B632277BEull || ps == 0x8544C5FD18DEFB2Dull ||
         ps == 0xEAE71A421361B1E9ull;
}

inline std::atomic<uint32_t> vram_mb{0}, scale{1}, shaders{0}, waits{0};
inline std::atomic<uint32_t> cached{0}, completed{0}, failures{0};
inline std::atomic<uint64_t> wait_us{0};
inline std::atomic<int> rtt{-1}, readback{0};
inline std::atomic<bool> warming{false}, active{false}, hud{false};
}
