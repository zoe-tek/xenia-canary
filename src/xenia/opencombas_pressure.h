#pragma once
#include <cstdint>

namespace xe::oc {
// GPU times are samples of the main queue every sixth frame. A single slow
// frame during loading should never reduce the filtering quality. Require
// sustained pressure and a lower recovery threshold to avoid flickering.
struct FilterPressure {
  bool reduced = false;
  uint32_t streak = 0;
  uint64_t last_sample = 0;

  void Sample(uint64_t frame, uint64_t us, uint32_t budget_us) {
    if (frame <= last_sample || frame - last_sample > 30) {
      *this = {};
    }
    last_sample = frame;
    const bool change =
        reduced ? us < (budget_us * 85u / 100u) : us >= budget_us;
    streak = change ? streak + 1 : 0;
    if (streak >= (reduced ? 10u : 3u)) {
      reduced = !reduced;
      streak = 0;
    }
  }
  bool ForFrame(uint64_t frame, bool eligible) {
    if (!eligible || frame < last_sample || frame - last_sample > 30) {
      *this = {};
    }
    return reduced;
  }
};
}  // namespace xe::oc
