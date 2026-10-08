#!/bin/bash
#SBATCH --job-name=Basalt_cube
#SBATCH --partition=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16384
#SBATCH --gres=gpu:1
#SBATCH --time=4-00:00:00
#SBATCH --output=%x.out   # Separates Log pro Job-Ausführung
#SBATCH --error=%x.err    # Separates Error-Log pro Job-Ausführung




echo $HOSTNAME >> output.txt
echo "Switching to $SLURM_SUBMIT_DIR"
cd $SLURM_SUBMIT_DIR

nvidia-smi >> output.txt
 

# before running spheres_ini 
#source ~/.bashrc
echo "Loading modules"
echo "cuda"
module load devel/cuda/12.6 
echo "hdf5"
module load lib/hdf5/1.12-gnu-11.4 

# run the code

../build/miluphcuda -A -c conserved_quantities_basalt.log -f data_basalt/particles.0000 -g -H -I rk2_adaptive -m materials/material.cfg -n 600 -M 1e-3 -t 0.1
 #>> output.txt 2> error.txt