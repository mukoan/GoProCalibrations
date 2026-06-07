#!/usr/bin/env python3
#
# File : ld_remove.py
# Brief: Remove lens distortion from video

import argparse
import cv2
import subprocess
import numpy as np


def load_calibration(yaml_path):
  """
  Loads and parses calibration file for camera parameters

  Params
    yaml_path:  path to calibration file

  Return
    camera intrinsic matrix, distortion coefficients
  """

  fs = cv2.FileStorage(yaml_path, cv2.FILE_STORAGE_READ)
  camera_matrix = fs.getNode("camera_matrix").mat()
  dist_coeffs = fs.getNode("distortion_coefficients").mat()
  fs.release()

  if camera_matrix is None or dist_coeffs is None:
    raise IOError(f"Error: Could not find calibration data in {yaml_path}")

  return camera_matrix, dist_coeffs

def get_video_resolution(video_path):
  """
  Open input video and access properties

  Params
    video_path:  path to input video

  Return
    width and height of video
  """

  cap = cv2.VideoCapture(video_path)
  if not cap.isOpened():
    raise IOError(f"Error: Could not open video {video_path}")

  w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
  h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
  cap.release()
  return w, h


def process_video(input_file, calibration_file, output_file):
  """
  Process the video to remove distortion

  Params
    input_file:  path to input video file
    calibration_file:  path to calibration file (standard or fisheye lens model)
    output_file:  path to output video file
  """

  # Get video dimensions
  width, height = get_video_resolution(input_file)

  # Load calibration
  K, D = load_calibration(calibration_path)

  fisheye = False

  # Check number of distortion coefficients to determine lens model to use
  if D.shape[0] == 4:
    fisheye = True

  # Setup video capture
  cap = cv2.VideoCapture(input_file)
  fps = cap.get(cv2.CAP_PROP_FPS)

  # Generate the undistortion maps
  if fisheye:
    map1, map2 = cv2.fisheye.initUndistortRectifyMap(K, D, np.eye(3), K, (width,height), cv2.CV_16SC2)
  else:
    map1, map2 = cv2.initUndistortRectifyMap(K, D, np.eye(3), K, (width,height), cv2.CV_16SC2)

  # Open an FFmpeg pipe to compress and write the output video
  ffmpeg_cmd = [
    'ffmpeg', '-y', '-f', 'rawvideo', '-vcodec', 'rawvideo',
    '-s', f'{width}x{height}', '-pix_fmt', 'bgr24', '-r', str(fps),
    '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', output_file
  ]
  proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

  while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
      break

    # Remove distortion
    undistorted_frame = cv2.remap(frame, map1, map2, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

    # Push frame directly to FFmpeg
    proc.stdin.write(undistorted_frame.tobytes())

  cap.release()
  proc.stdin.close()
  proc.wait()


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Remove distortion from video")
  parser.add_argument("-i", "--input", help="Path to input video file")
  parser.add_argument("-c", "--calibration", help="Path to calibration file")
  parser.add_argument("-o", "--output", help="Path for output video file")

  args = parser.parse_args()
  process_video(args.input, args.calibration, args.output)
