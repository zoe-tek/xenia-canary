OpenCombas v15 Graphics Test 7
Windows x64  |  Linux via Proton Experimental

GRAPHICS7
Quality and Ultra use native resolution for the campaign map.
Combat returns to 2X on Quality and 3X on Ultra.
Set opencombas_native_globe to false under [D3D12] for a comparison.
Full readback and the existing garage shader waits remain enabled.

At startup, "CH field warm-up" reports up to two extra field pipelines
derived from your own shader cache. Zero additions can mean that the
variants are already cached or that the source shaders are missing.

On Ultra, three GPU samples at or above 15 ms during rocket effects
can temporarily relax forced 16x anisotropic filtering to 4x. Textures
requesting more keep the game's setting. Resolution stays at 3X.
Set opencombas_effect_budget_us to 0 in [D3D12] to keep 16x forced.
Disabling opencombas_gpu_timing also disables adaptive filtering.

The client reuses idle API connections for war.opencombas.org. Disable
opencombas_http_reuse under [Live] to open a new connection each time.
"CH http" logs timings for requests. Peer RTT is a separate measurement.

MULTIPLAYER TEST
Quality and Ultra keep large garage surfaces at native resolution while the match
lobby previews the field map. Check for 1X in the lobby and 2X or 3X in combat.
The log should show "CH deployment lobby opened" and "CH garage native".
Set opencombas_native_lobby to false in [D3D12] for a comparison.

At startup, combat_variants counts additional single-sample pipelines
prepared from compatible cached shaders. Zero is normal if already cached.
To compare, set opencombas_combat_prewarm to false in [D3D12].

After the completed match session is deleted, up to two specific main
thread delays are reduced from 200 to 50 ms. Look for "CH match return
delay" and verify that both the profile and parts save normally. To
restore the original waits set opencombas_quick_match_return to false
in [GPU]. Restart the client after changing any of these settings.

GARAGE AND TRIAL RETURN
Quality and Ultra use native resolution for garage surfaces up to 1920 pixels wide,
including the 1920 x 960 depth pass. This trades shadow resolution for
speed. Look for 1X on entering the garage and 2X or 3X in the trial. The scale
in CH perf is the configured scale after hardware limits. garage_native
shows the temporary override. Check the wheels and cockpit before Change.

Full readback remains enabled. Large native garage snapshots can stay
in GPU memory until a guest CPU access. The pool is limited to 256 MiB.
Small targets and frequently read surfaces keep the regular path. Check
"CH garage snapshots" in xenia.log. To compare, set
opencombas_garage_snapshots = false in [D3D12] and restart.
Set opencombas_native_garage = false to keep the normal preset scale.

Hold Back (Select) as usual to end the multiplayer garage trial. After
the countdown the game normally requests two fixed 200 ms delays. This
experimental build shortens each to 16 ms only on the recognized trial
path and game call site. Other waits, network timeouts and the countdown
are unchanged. Look for "CH trial return delay" and "CH slow frame".
To restore stock waits, set opencombas_quick_trial_exit = false in [GPU].
Restart after changing settings.

ULTRA EFFECTS
With supported D3D12 drivers, Ultra shades selected additive particle
draws at 2x2. Check smoke and flashes for blocky edges. Set
opencombas_effect_vrs = false in [D3D12] for a comparison. Restart after
changing settings. CH perf reports eligible effect_draws and active
vrs_draws during each interval. Both counts can be zero outside combat.

Cached rocket pipelines get priority at startup. Warm-up prepares missing
RGB or RGBA variants from locally cached additive effects. Look for
"CH effect warm-up" in xenia.log. First-time shaders can still hitch.
Pipeline protection for one-time paint draws stays on.
GET STARTED
The included OpenCombas patch requires a matching executable hash.
Check xenia.log for actual patch application. Loading the patch database
alone does not mean the edits were applied.
Use your own copy of Chromehounds. On Linux put the game in Chromehounds/
next to Play.sh or set CHROMEHOUNDS_XEX to the absolute path to default.xex.
The launcher also checks ~/Downloads/opencombas_v15/Chromehounds/default.xex.
Use ./Play.sh --check to review the launch arguments. Set PROTON_PATH to
override Proton Experimental. Run ./Play.sh offline or ./Multiplayer.sh.
If the unzipper drops permissions, run chmod +x Play.sh Multiplayer.sh.

On Windows use Offline.cmd or Multiplayer.cmd with the x64 VC++ runtime
and a D3D12 driver. Open the game from File > Open or drop default.xex onto
the launcher. On first run choose No at the guide prompt, then set up a
profile. Only Multiplayer launchers opt into OpenCombas network services.

PRESETS
Open SelectPreset.sh on Linux or SelectPreset.cmd on Windows. You can
also choose a preset in F6 while playing. The selection is saved to
Preset.txt and takes effect the next time you start via a launcher. On Linux ./Multiplayer.sh quality overrides it for one run.
  performance   1x   FSR 1.0      game texture filtering
  balanced      1x   FSR + FXAA   4x anisotropic filtering
  quality       2x   CAS          8x anisotropic filtering
  ultra         3x   bilinear     16x anisotropic filtering
FSR is spatial upscaling when the window is larger than the game output.
At 1:1 it can sharpen instead. Quality and Ultra scale large render targets
and leave aligned pitches up to 640 pixels at 1x. Both use the garage setting above and host RTV targets.
The launcher requests a scale. Hardware limits can reduce it. The additional
guard caps scale at 1x below 6 GiB dedicated VRAM or without tiled resources,
and 2x below 12 GiB. These conservative thresholds do not guarantee speed.

PERFORMANCE LOG
While the game is presenting frames, xenia/xenia.log records CH perf about
every two seconds even if F8 is off. fps and avg_ms describe guest swaps.
max_ms is the longest swap interval in the sample. over50ms counts intervals
over 50 ms. rtt_ms is the highest available connected peer round trip, or NA.
waits_total and wait_ms_total are cumulative for the Chromehounds draw fix.
Set opencombas_log_performance to false under GPU to stop these samples.

STORAGE
This package uses local XStorage because the OpenCombas server reported the
service disabled. Keep xenia/xstorage and xenia/content together with your
profile. A local save does not confirm that any server data was synchronized.
Network matchmaking and game transport use the same settings as Test 1.

TEST CONTROLS
F8 toggles the performance overlay. F4 cycles readback. Use Full for testing.
F6 adjusts post-processing during play. Launchers reapply the preset at startup.
The HUD shows guest FPS, average frame interval in ms, actual horizontal
scale and readback. SH counts shaders known to the emulator. WAIT and the
next ms field count the additional Chromehounds pipeline waits and their
cumulative time since startup. RTT is the highest measured round trip in
milliseconds among mapped, connected GNS peers, sampled about every second.
Two dashes mean no ping measurement is available. This is not server latency.

CACHE AND TIMING
The first run learns shaders during play. Later runs finish cached jobs before
launch. A progress panel may flash by on a warm driver cache. Check xenia.log
for "OpenCombas warm-up", "OpenCombas: VRAM" and "CH pending draw".
In xenia/xenia-canary-netplay.config.toml, set opencombas_prewarm to false for
background compilation or opencombas_pacing to false for original VSync timing.
Leave d3d12_chromehounds_wait_for_shaders enabled for the garage fix.
Set Cache.txt to trial for a separate persistent cache in xenia/cache_trial.
Switch back to main to reuse your regular cache. The two settings isolate
Xenia shader storage and leave your saves and driver cache alone.
New effects can still hitch on first use. With Xenia closed, move the
xenia/cache_host/shaders folder to a backup to relearn shaders. Restore it
to reuse the previous cache. Keep caches local. No shared shader pack is needed.

TEST CHECKLIST
Try Balanced first, check skins before Change, deploy and note any stutter,
missing effects, audio drift, HUD problems or relay disconnects. Restart the
same preset before comparing Quality. Try Performance if FXAA softens text.
Ultra may run slowly even on a GPU with ample memory.

The original ZIP has no game, account, caches or saves. Keep the used folder
private. Progress here is separate from other copies, but online changes can
affect the same account. Close other copies before playing.
Based on Xenia Canary 22f90086, Netplay 3d13373e, OpenCombas a4cf5fe7 and
OpenCombas GameNetworkingSockets 5552f619. Experimental, not a stable release.
