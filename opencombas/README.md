# OpenCombas v15 development source

The Windows x64 client combines [Canary 22f90086](https://github.com/xenia-canary/xenia-canary/commit/22f90086f83326cefe4ea13153f96dc4d7df038e), [Netplay 3d13373e](https://github.com/AdrianCassar/xenia-canary/commit/3d13373e2d1a49ddbd6fd51912a631484bc0f8f4) and the multiplayer client changes in [OpenCombas v13.1](https://github.com/OpenCombas/xenia-canary/commit/a4cf5fe7fd015022a79b40354ab86d7816136953). This intermediate Netplay revision has the matching socket interfaces and includes the December Canary GPU work. Its author date predates the rebase. The newer Netplay socket rewrite is excluded.

The [OpenCombas GNS fork](https://github.com/OpenCombas/GameNetworkingSockets/commit/5552f6192a25e3a9f4f20e96812322440e1e117b) replaces the unavailable 77d1e387 pin. Both custom network interface functions exist and linked in local testing. Protocol compatibility with v14 and the live service still needs testing. The server gateway and GDB stub are excluded. No game, server credentials, player identifiers, saves, local machine settings or v14 binary modifications are included.

## Windows development build

Use a short checkout path and a Git working copy. The bundle contains the complete tracked project with pinned submodule references. Its dependencies download during the build. See [building prerequisites](../docs/building.md). Use Visual Studio C++ tools, Windows 11 SDK, Vulkan SDK, Git, recent Python 3 and CMake 3.20 or newer. A VS developer shell is recommended.

    git clone OpenCombas-v15-source.bundle v15
    cd v15
    python opencombas/build.py

From an existing checkout use only the last command. The helper prepares a fresh sibling folder named OpenCombas-v15-dev and refuses to overwrite an existing folder. Run Offline.cmd with your own game first. The multiplayer launcher uses the OpenCombas service addresses and requests network mode 2. Use a test profile. The settings omit static relay credentials and rely on the service for temporary ones. Offline mode is an emulator setting, not network isolation.

Full uses Canary's on-demand resolve path. No phase switch is needed for this test. The title bar reports the configured mode. F4 cycles modes and displays a notification. The older global auto setting is translated to full during startup. Test using the supplied clean settings and avoid importing game-specific overrides.

## Verification

On Linux, seven translation units compiled to objects with Clang using locally available headers, including the GNS transport with XE_GNS_ENABLED, signaling, logging, gamerpic JSON, command processor, memory and shared memory. This is a partial compile. WinSock, Windows adapters, the complete Windows application and D3D12 require the Windows toolchain. No live connections or in-game tests were made.

Run python opencombas/test_filters.py with clang++ to test extracted search logic using simplified in-memory data. The Linux GNS check builds the 39 library and generated sources against system protobuf and OpenSSL. From the root with the GNS submodule initialized, run python opencombas/test_gns.py with Clang, pkg-config, protoc and development headers installed. It sends two reliable messages over an in-process pair. It does not test signaling, NAT traversal, Xbox sockets or matchmaking.

For acceptance, check wheel and cockpit skins before using Change, repeat deployment, compare frame times on the same map, and test returning to the garage. Then verify sign-in, squad rank and size filtering, duplicate search results, session join, chat, peer movement, disconnect and rejoin with another consenting tester. Verify direct and relay connections on different networks before distribution. Check for required title updates and assets separately.
