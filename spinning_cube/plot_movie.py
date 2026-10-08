import numpy as np
import h5py
import matplotlib.pyplot as plt
import os
import argparse
import re
import matplotlib
matplotlib.use('Agg')

"""
Plot particle distributions from simulation output files as a movie in 3d.
This script reads miluphcuda HDF5 output files (e.g., particles.0000.h5, particles.0001.h5, ...)
and generates a series of plots showing the particle positions at each timestep. The plots are saved as PNG files
in a directory named 'movie_frames', which can be combined into a movie using external tools like ffmpeg.
"""

def _infer_spacing(coords):
    """Infer particle spacing from a 1D array of coordinates."""
    unique_coords = np.unique(coords)
    if len(unique_coords) < 2:
        return None
    diffs = np.diff(np.sort(unique_coords))
    # Filter out near-zero differences
    diffs = diffs[diffs > 1e-9]
    if len(diffs) == 0:
        return None
    # Use a histogram to find the most common spacing
    hist, bins = np.histogram(diffs, bins=100)
    return bins[np.argmax(hist)]

parser = argparse.ArgumentParser(description='Generate movie frames from miluphcuda HDF5 output.')
parser.add_argument(
    '--start-frame',
    type=int,
    default=0,
    help='First simulation frame to plot (default: 0).',
)
parser.add_argument(
    '--file-prefix',
    default='particles',
    help='Prefix of HDF5 frame files (default: particles).',
)
parser.add_argument(
    '--dt',
    type=float,
    default=0.00001,
    help = 'Time step size (default: 0.00001).',
)
parser.add_argument(
    '--data-dir',
    default='data_basalt_corr',
    help='Directory containing HDF5 frame files (default: data_basalt_corr).',
)
parser.add_argument(
    '--output-dir',
    default='movie_frames',
    help='Directory to save movie frames (default: movie_frames).',
)
args = parser.parse_args()
if args.start_frame < 0:
    parser.error('--start-frame must be non-negative')
if not args.file_prefix:
    parser.error('--file-prefix must not be empty')

# Create output directory for frames
script_dir = os.path.dirname(os.path.realpath(__file__))
data_dir = os.path.join(script_dir, args.data_dir)
output_dir = os.path.join(script_dir, args.output_dir)
os.makedirs(output_dir, exist_ok=True)
# Find all HDF5 particle files
particle_files = []
for filename in os.listdir(data_dir):
    match = re.fullmatch(
        rf'{re.escape(args.file_prefix)}\.(\d+)\.h5',
        filename,
    )
    if match and int(match.group(1)) >= args.start_frame:
        particle_files.append((int(match.group(1)), filename))
particle_files.sort()

# Determine axis limits from the first frame to use for all frames to KEEP ZOOM CONSTANT
fixed_half_span = None

if particle_files:
    with h5py.File(os.path.join(data_dir, particle_files[0][1]), 'r') as f:
        pos = f['x'][:]
    if pos.ndim == 1:
        pos = pos.reshape(1, -1)
    
    # Find the bounding box of the data
    min_coords = np.min(pos, axis=0)
    max_coords = np.max(pos, axis=0)
    
    # Calculate the largest span
    max_span = np.max(max_coords - min_coords)
    if max_span == 0: max_span = 1.0
    
    # Set fixed span based on first frame (constant zoom level)
    fixed_half_span = max_span / 2 * 1.5  # Add 50% buffer to keep them in view longer
else:
    fixed_half_span = 1.0

# Loop over each particle file and generate a plot
for frame_number, particle_file in particle_files:
    with h5py.File(os.path.join(data_dir, particle_file), 'r') as f:
        pos = f['x'][:]
        rho = f['rho'][:]
        vel = f['v'][:]
    if pos.ndim == 1:
        pos = pos.reshape(1, -1)

    # Calculate dynamic center to track the system
    min_coords = np.min(pos, axis=0)
    max_coords = np.max(pos, axis=0)
    center = (max_coords + min_coords) / 2
    
    # Use FIXED span to prevent balls from looking smaller (constant zoom)
    lim_min = center - fixed_half_span
    lim_max = center + fixed_half_span

    x = pos[:, 0]
    y = pos[:, 1]
    z = pos[:, 2]

    time_step_size = args.dt # assuming constant time step size; adjust as needed

    colors = np.linalg.norm(vel, axis=1)
    color_label = 'Velocity magnitude (m/s)'

    fig = plt.figure(figsize=(8, 8)) # Use a square figure for better aspect ratio
    ax = fig.add_subplot(111, projection='3d')
    sc = ax.scatter(x, y, z, c=colors, cmap='viridis', s=10)
    
    ax.set_title(f'Particle velocity at t = {frame_number * time_step_size:.3f} s', fontsize=20)
    ax.set_xlabel('X (m)', fontsize=18, labelpad=15)
    ax.set_ylabel('Y (m)', fontsize=18, labelpad=15)
    ax.set_zlabel('Z (m)', fontsize=18, labelpad=15)
    ax.tick_params(axis='both', which='major', labelsize=16, pad=5)
    # make dynamic limits based on location of the particles
    ax.set_xlim(-3 , 3)
    ax.set_ylim(-3 , 3)
    ax.set_zlim(-3 , 3)
    ax.set_box_aspect([1,1,1])  # Set aspect ratio to be equal
    cbar = plt.colorbar(sc, shrink=0.6, pad=0.15)
    cbar.set_label(color_label, fontsize=18, labelpad=10)
    cbar.ax.tick_params(labelsize=16)
    plt.tight_layout()
    frame_filename = os.path.join(output_dir, f'frame_{frame_number:04d}.png')
    plt.savefig(frame_filename, dpi=300)
    plt.close(fig)
print(
    f'Generated {len(particle_files)} frames starting at frame '
    f'{args.start_frame} in directory: {output_dir}'
)
