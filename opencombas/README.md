# V15 Graphics5 developer guide

This is an unofficial source branch for review. The branch starts at OpenCombas v13.1 (`a4cf5fe7`). The current OpenCombas default branch has a different history, packaging and resources. Review the networking, graphics and build changes separately before integrating them. Preserve upstream's current resources and release workflows when porting changes.

## Review order

1. [Netplay source sync](https://github.com/zoe-tek/xenia-canary/commit/c61e42c) imports the public Netplay tree while keeping the base repository's GitHub workflows.
2. [Canary and OpenCombas integration](https://github.com/zoe-tek/xenia-canary/commit/11697c2) combines the readback path, multiplayer support, GNS dependency and initial tests.
3. [Graphics5 changes after integration](https://github.com/zoe-tek/xenia-canary/compare/11697c2...b807cdf) include the build port, [session fixes](https://github.com/zoe-tek/xenia-canary/commit/b7887d9), [rendering and telemetry](https://github.com/zoe-tek/xenia-canary/commit/e59b7dd), native build adjustments and packaging. Review these together because the HUD and transport share telemetry.

The Windows x64 client combines [Canary 22f90086](https://github.com/xenia-canary/xenia-canary/commit/22f90086f83326cefe4ea13153f96dc4d7df038e), [Netplay 3d13373e](https://github.com/AdrianCassar/xenia-canary/commit/3d13373e2d1a49ddbd6fd51912a631484bc0f8f4) and the multiplayer client changes in [OpenCombas v13.1](https://github.com/OpenCombas/xenia-canary/commit/a4cf5fe7fd015022a79b40354ab86d7816136953). This intermediate Netplay revision has the matching socket interfaces and includes the December Canary GPU work. Its author date predates the rebase. The newer Netplay socket rewrite is excluded.

The [OpenCombas GNS fork](https://github.com/OpenCombas/GameNetworkingSockets/commit/5552f6192a25e3a9f4f20e96812322440e1e117b) supplies the network interface functions. Static TURN credentials are blank. The service can issue temporary credentials. Keep local profiles, logs, caches, game files and SDKs out of this checkout.

## OpenCombas default branch sync

The merge of [0aefcb398](https://github.com/OpenCombas/xenia-canary/commit/0aefcb398440d64c272ce2c457e8b8a84cb95973) retains the Graphics5 tree as its base. Future merges can start from this upstream revision. The release workflows, title update, starter profiles and game patches from that branch stay outside the v15 checkout and package. A direct tree comparison against the default branch will show those files as removed. Use the individual changes for upstream review.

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
git clone --branch v15-graphics5 --single-branch https://github.com/zoe-tek/xenia-canary.git src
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
python3 src/opencombas/package.py out/bin/Windows/xenia_canary_netplay.exe OpenCombas-v15-Graphics5
```

The packager uses explicit inputs, defaults to offline mode and refuses to replace an existing output. Keep the original clean archive separate from the installation you play with. Supply the game and any title updates independently. On Linux set `CHROMEHOUNDS_XEX` to your own executable outside the repository.

## Verification

Run python opencombas/test_filters.py with clang++ to test extracted search logic using simplified in-memory data. The Linux GNS check builds the 39 library and generated sources against system protobuf and OpenSSL. From the root with the GNS submodule initialized, run python opencombas/test_gns.py with Clang, pkg-config, protoc and development headers installed. It sends two reliable messages over an in-process pair. It does not test signaling, NAT traversal, Xbox sockets or matchmaking.

For acceptance, check wheel and cockpit skins before using Change, repeat deployment, compare frame times on the same map, and test returning to the garage. Then verify sign-in, squad rank and size filtering, duplicate search results, session join, chat, peer movement, disconnect and rejoin with another consenting tester. Verify direct and relay connections on different networks before distribution. Check for required title updates and assets separately.
