# Graphics7 developer guide

This review branch starts at [OpenCombas 0aefcb398](https://github.com/OpenCombas/xenia-canary/commit/0aefcb398440d64c272ce2c457e8b8a84cb95973). Review the engine and Netplay import first, then the cross-build, XAM, graphics and packaging commits. The upstream workflows and resource tree are unchanged.

## Graphics7 tests

- Run `python3 opencombas/perf_report.py /path/to/xenia.log` to summarize API transfers and return phases locally. For a completed match it measures the last leave before reporting-session deletion, the first campaign map request and the next join call. A trial uses the first shortened wait as its starting point. Neither interval measures when the screen becomes interactive.
- Compare `CH http` transfers with and without connection reuse. The four idle handles belong to one client. Transfers remain synchronous. The trace reports DNS, incremental TCP and TLS times, and cumulative first-byte and total times in milliseconds. The new trace omits URLs and player IDs. Keep raw emulator logs private.
- Each `CH timing` window reports aggregate process CPU core milliseconds per swap, command-list replay and submission time, fence waits and samples of D3D12 queue work. The counters overlap. GPU samples sum command-list durations on every sixth frame and exclude gaps between submissions. A zero sample count means no data. This measures neither device utilization nor display latency.
- Check `effective_scale` on the globe, in the garage and on deployment. When eligible Ultra effects are active, three completed samples above the budget can relax the 16x override. Ten samples below 85% of budget restore it. The override also resets after 480 frames without an eligible effect, on loss of timing samples or on entry to a native menu. To test both transitions on a fast GPU, temporarily set `opencombas_effect_budget_us = 8000` and restart. Restore 15000 for normal testing.
- Run `python3 opencombas/test_perf_report.py` and `clang++ -std=c++20 -Isrc opencombas/test_pressure.cc -o /tmp/oc-pressure && /tmp/oc-pressure` from the repository root.

## Portable patch

The standalone packager copies the tracked Chromehounds patch from [resources/patches](../resources/patches/) into `xenia/patches/` unchanged. Xenia checks both title ID and executable hash before applying the three edits. A patch database load message confirms discovery only. Check the log for individual application messages on a compatible build. The upstream Windows workflow continues to stage the complete resource directory.

The [Canary prototype patch](https://github.com/xenia-canary/game-patches/blob/main/patches/534507D4%20-%20Chromehounds%20%28prototype%29.patch.toml) identifies `EC12F1293810BF8F` as the prototype. Both tested versions below have different instructions at these addresses. Keep any future version-specific edits in a separate patch with its own verified offsets.

| Guest address | Base game `597AE7DD3F1BC0C2` | Updated game `A3F26A08CE7087ED` |
| --- | --- | --- |
| `82770778` | Add | Register move |
| `8244CA70` | Compare | Load argument for a call |
| `82441E30` | Register move | Function call followed by a result check |

The Graphics7 return-delay hook checks a separate guest return address (`823A2268`). Shader prewarming and lobby resolution changes run in the emulator. The patch would change game behavior even though none of its addresses coincide with that hook.

To verify the standalone package with Python 3.11 or later and the networking submodule initialized, run `python3 opencombas/test_package.py`. It uses a temporary placeholder executable.

## Source revisions

The Windows x64 client combines [Canary 22f90086](https://github.com/xenia-canary/xenia-canary/commit/22f90086f83326cefe4ea13153f96dc4d7df038e), [Netplay 3d13373e](https://github.com/AdrianCassar/xenia-canary/commit/3d13373e2d1a49ddbd6fd51912a631484bc0f8f4) and the multiplayer client changes in [OpenCombas v13.1](https://github.com/OpenCombas/xenia-canary/commit/a4cf5fe7fd015022a79b40354ab86d7816136953). This intermediate Netplay revision has the matching socket interfaces and includes the December Canary GPU work. Its author date predates the rebase. The newer Netplay socket rewrite is excluded.

The [OpenCombas GNS fork](https://github.com/OpenCombas/GameNetworkingSockets/commit/5552f6192a25e3a9f4f20e96812322440e1e117b) supplies the network interface functions. Static TURN credentials are blank. The service can issue temporary credentials. Keep local profiles, logs, caches, game files and SDKs out of this checkout.

## Multiplayer behavior

- Keep the newer ordinal-based XLive message dispatch, squad filtering, GNS transport, F4 notifications, shader management and pacing. The multiplayer launchers request normal guest speed and a 60 Hz limit. Offline defaults remain unchanged.
- Chromehounds can return to the title screen when an unsupported stats write fails. As in upstream c7d5ffb, acknowledge the unsupported session, out-of-game and missing arbitration cases without submitting the rejected stats. Check the log for `Chromehounds: skipped stats write`. This does not confirm a leaderboard update.
- Remote gamer pictures can fall back to the supplied tile ID for either size. Keep key validation. Storage path lookup returns a missing-user error for an empty local slot instead of dereferencing a missing profile.

## What to test

- Full readback stays enabled. Canary tracks pending resolves on demand. F4 remains available for diagnosis. Check the wheels and cockpit on first garage entry before opening Change, then repeat with a warm cache.
- Test the native garage scale override and deferred GPU snapshots separately. Check the return to full trial resolution, shadows and HUD. Hold Back or Select to exit a garage trial and check timing with quick exit enabled and disabled.
- Use the same firing group and camera angle for heavy effects. Compare frame times with and without effect VRS on supported D3D12 hardware. Record the active scale and shader wait counts. F8 displays performance and the log samples peer RTT when a connection is available.
- Compare Balanced, Quality and Ultra. Hardware limits can reduce the requested scale. See the [launcher guide](portable/README.txt) for individual switches, presets and log fields.

## Checkout

Use a fresh parent directory. The cross-build helper expects the checkout to be named `src`.

```sh
# Use a local checkout or remote containing the Graphics7 commits.
git clone --branch v15-graphics7-review --single-branch "$GRAPHICS7_REPO" src
git -C src submodule update --init --jobs 4
```

## Windows x64

Follow the [build prerequisites](../docs/building.md). From a Visual Studio developer shell run `cd src` then `python opencombas/build.py`. This runs the native Release build and stages a clean portable directory and ZIP beside the checkout. Native Windows builds need independent verification. The development build used the Linux cross-toolchain below.

## Linux to Windows x64

Use a case-sensitive filesystem and a short parent path. Install Clang 23 with clang-cl, lld-link, llvm-lib, llvm-rc, llvm-ml64 and llvm-mt, Ninja, Wine, Python 3, glslangValidator and SPIR-V Tools. Prepare these directories beside `src` with your own licensed tools.

| Path | Expected contents |
| --- | --- |
| `env/bin/cmake` | CMake 3.31.10, e.g. from a Python virtual environment |
| `sdk/crt`, `sdk/sdk` | xwin 0.10 x64 splat with MSVC CRT and Windows SDK 10.0.26100. Check [setenv](cross/setenv) for the include and library layout. |
| `fx` | x64 fxc.exe and d3dcompiler_47.dll from Windows SDK C++ 10.0.26100.7627 |
| `bin/protoc` | Linux protoc 21.12 matching vendored Protobuf 3.21.12 |

Run from the parent directory. The helper creates a Wine prefix, generates missing headers and adds case aliases in local include directories. Use a dedicated writable SDK copy.

```sh
JOBS=6 bash src/opencombas/cross/Rebuild.sh
python3 src/opencombas/package.py out/bin/Windows/xenia_canary_netplay.exe OpenCombas-v15-Graphics7
```

The packager uses explicit inputs, defaults to offline mode and refuses to replace an existing output. Keep the original clean archive separate from the installation you play with. Supply the game and any title updates independently. On Linux set `CHROMEHOUNDS_XEX` to your own executable outside the repository.

## Verification

Run python opencombas/test_filters.py with clang++ to test extracted search logic using simplified in-memory data. The Linux GNS check builds the 39 library and generated sources against system protobuf and OpenSSL. From the root with the GNS submodule initialized, run python opencombas/test_gns.py with Clang, pkg-config, protoc and development headers installed. It sends two reliable messages over an in-process pair. It does not test signaling, NAT traversal, Xbox sockets or matchmaking.

For acceptance, check wheel and cockpit skins before using Change, repeat deployment, compare frame times on the same map, and test returning to the garage. Then verify sign-in, squad rank and size filtering, duplicate search results, session join, chat, peer movement, disconnect and rejoin with another consenting tester. Verify direct and relay connections on different networks before distribution. Check for required title updates and assets separately.
