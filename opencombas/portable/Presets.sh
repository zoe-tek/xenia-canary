case "${1:-balanced}" in
  performance) scale=1; aa=none; effect=fsr; af=-1 ;;
  balanced) scale=1; aa=fxaa; effect=fsr; af=3 ;;
  quality) scale=2; aa=none; effect=cas; af=4 ;;
  ultra) scale=3; aa=none; effect=bilinear; af=5 ;;
  *) echo "Choose performance, balanced, quality or ultra."; exit 2 ;;
esac
threshold=0
if ((scale > 1)); then threshold=640; fi
graphics=("--draw_resolution_scale_x=$scale" "--draw_resolution_scale_y=$scale"
          "--draw_resolution_scale_threshold=$threshold" "--anisotropic_override=$af"
          "--postprocess_antialiasing=$aa" "--postprocess_scaling_and_sharpening=$effect"
          "--render_target_path_d3d12=rtv")
