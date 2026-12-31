#pragma once
#include <atomic>
#include <chrono>
#include <cstdint>
#include <string_view>

// Limit the trial exit workaround to the multiplayer garage -> lobby ->
// practice map sequence, and to two delays after a sustained Back press.
namespace xe::oc {
struct TrialExit {
  enum class Scene { other, garage, leaving, trial };
  std::atomic<Scene> scene{Scene::other};
  std::atomic<int64_t> pressed{0}, armed{0};
  std::atomic<unsigned> used{0};

  static int64_t Millis() {
    return std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count();
  }
  void Map(std::string_view path) {
    auto prev = scene.load();
    Scene next = Scene::other;
    if (path == "\\mapdata\\map\\m99_026") {
      next = Scene::garage;
    } else if (path == "\\mapdata\\map\\m99_025" &&
               (prev == Scene::garage || prev == Scene::leaving)) {
      next = Scene::leaving;
    } else if (path == "\\mapdata\\map\\m18_003" &&
               (prev == Scene::leaving || prev == Scene::trial)) {
      next = Scene::trial;
    }
    if (next != prev) {
      pressed = armed = 0;
      used = 0;
      scene = next;
    }
  }
  void Poll(bool back) {
    if (scene.load(std::memory_order_relaxed) != Scene::trial) return;
    if (!back) {
      if (pressed.load()) pressed = 0;
      return;
    }
    auto now = Millis();
    if (!pressed.load()) pressed = now;
    if (now - pressed.load() >= 1800) armed = now;
  }
  bool Consume() {
    const int64_t t = armed.load();
    if (!t || scene.load() != Scene::trial || Millis() - t > 12000 ||
        used.load() >= 2) return false;
    return used.fetch_add(1) < 2;
  }
};
inline TrialExit trial_exit;
}  // namespace xe::oc
