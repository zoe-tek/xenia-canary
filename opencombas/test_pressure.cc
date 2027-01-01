#include <cassert>
#include "xenia/opencombas_pressure.h"

int main() {
  xe::oc::FilterPressure pressure;
  auto sample = [&](uint64_t frame, uint64_t us) {
    pressure.Sample(frame, us, 15000);
    return pressure.ForFrame(frame + 2, true);
  };
  assert(!sample(6, 45000));
  assert(!sample(12, 11000));
  assert(!sample(18, 15000));
  assert(!sample(24, 16000));
  assert(sample(30, 16500));
  for (int i = 36; i <= 90; i += 6) {
    assert(sample(i, 14000));
  }
  for (int i = 96; i <= 144; i += 6) {
    assert(sample(i, 12000));
  }
  assert(!sample(150, 12000));
  assert(!sample(156, 15500));
  assert(!sample(162, 15500));
  assert(sample(168, 15500));
  assert(!pressure.ForFrame(169, false));
  assert(!sample(174, 15500));
  assert(!sample(180, 15500));
  assert(sample(186, 15500));
  assert(!pressure.ForFrame(217, true));
}
