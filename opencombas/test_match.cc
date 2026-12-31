// Build from the repository root with clang++ -std=c++20 -Isrc opencombas/test_match.cc
#include <cassert>
#include "xenia/opencombas_match.h"

int main() {
  xe::oc::MatchState match;
  assert(!match.Consume(100));
  match.Open(15);
  match.Close(13);  // An unrelated session must not end the preview.
  assert(match.lobby == 15);
  match.Close(15);
  assert(!match.lobby);
  match.Returned(100);
  assert(match.Consume(101));
  assert(match.Consume(151));
  assert(!match.Consume(201));
  match.Returned(200);
  assert(!match.Consume(1700));  // Expired.
  match.Returned(3000);
  match.Open(19);
  assert(!match.Consume(3010));
  match.Close(19);
  assert(!match.Consume(3011));
  match.Returned(4000);
  match.Reset();
  assert(!match.Consume(4001));
}
