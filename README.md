# Calibration for GoPro Video

This repo contains calibrations for the GoPro Hero 3+ Silver and
GoPro Hero 10. The files are OpenCV FileStorage YAML format.

The calibrations can be generated using my [camera calibration tools](https://github.com/mukoan/TechDemo/tree/master/calibration).

Calibration filenames `*-std.yaml` use the standard lens model,
filenames `*-f.yaml` use the fisheye model.

## Removing Distortion from Video

The `ld_remove.py` script can be used to remove distortion from video.

### Dependencies
- Python 3
- Python modules: OpenCV, numpy, argparse, subprocess
- FFmpeg

### Example

```
ld_remove.py --input video.mp4 --calibration calibration.yaml --mode scale --output dedistorted.mp4
```

