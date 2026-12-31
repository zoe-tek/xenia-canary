@echo off
setlocal
cd /d "%~dp0"
set "graphics="
findstr /i /x "balanced" Preset.txt >nul && set "graphics=--draw_resolution_scale_x=1 --draw_resolution_scale_y=1 --draw_resolution_scale_threshold=0 --anisotropic_override=3 --postprocess_antialiasing=fxaa --postprocess_scaling_and_sharpening=fsr --render_target_path_d3d12=rtv"
findstr /i /x "quality" Preset.txt >nul && set "graphics=--draw_resolution_scale_x=2 --draw_resolution_scale_y=2 --draw_resolution_scale_threshold=640 --anisotropic_override=4 --postprocess_antialiasing=none --postprocess_scaling_and_sharpening=cas --render_target_path_d3d12=rtv"
findstr /i /x "performance" Preset.txt >nul && set "graphics=--draw_resolution_scale_x=1 --draw_resolution_scale_y=1 --draw_resolution_scale_threshold=0 --anisotropic_override=-1 --postprocess_antialiasing=none --postprocess_scaling_and_sharpening=fsr --render_target_path_d3d12=rtv"
findstr /i /x "ultra" Preset.txt >nul && set "graphics=--draw_resolution_scale_x=3 --draw_resolution_scale_y=3 --draw_resolution_scale_threshold=640 --anisotropic_override=5 --postprocess_antialiasing=none --postprocess_scaling_and_sharpening=bilinear --render_target_path_d3d12=rtv"
if not defined graphics (
 echo Set Preset.txt to performance, balanced, quality or ultra.
 pause
 exit /b 2
)
findstr /i /x "trial" Cache.txt >nul
if not errorlevel 1 (
 set "graphics=%graphics% --cache_root=cache_trial"
) else (
 findstr /i /x "main" Cache.txt >nul || exit /b 2
)
cd xenia
"xenia_canary_netplay.exe" --network_mode=2 --time_scalar=1.0 --framerate_limit=60 --auto_check_updates=false %graphics% %*
