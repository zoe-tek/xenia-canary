#!/usr/bin/env bash
# Incremental Release build using this workspace's local SDK and checkout.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
cd -- "$here/../../.."
[[ "$here" -ef src/opencombas/cross ]] || { echo "Clone into a directory named src. See opencombas/README.md."; exit 1; }
source "$here/setenv"
for path in sdk/sdk/include/um/windows.h sdk/crt/include/vector bin/protoc fx/fxc.exe env/bin/cmake src/CMakeLists.txt; do
    [[ -f $path ]] || { printf 'Missing local dependency %s\n' "$path" >&2; exit 1; }
done
python3 "$here/cases.py"
mini=src/third_party/miniupnp/miniupnpc
if [[ ! -s $mini/miniupnpcstrings.h || $mini/VERSION -nt $mini/miniupnpcstrings.h ]]; then
    sed -E "s@^#define OS_STRING .*@#define OS_STRING \"MSWindows/10.0\"@;s@^#define MINIUPNPC_VERSION_STRING .*@#define MINIUPNPC_VERSION_STRING \"$(cat "$mini/VERSION")\"@" "$mini/miniupnpcstrings.h.in" > "$mini/miniupnpcstrings.h"
fi
cmake -S src -B out -G Ninja -DCMAKE_TOOLCHAIN_FILE="$here/win.cmake" -DXE_HOST_PROTOC="$BASE/bin/protoc" -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE=/usr/bin/python3
nice -n 10 ninja -C out -j"${JOBS:-6}" xenia-app
exe=out/bin/Windows/xenia_canary_netplay.exe
file "$exe"
sha256sum "$exe"
