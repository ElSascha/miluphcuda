# Generate a csv file with relevant data for analysis
import pandas as pd
import numpy as np
import sys
import getopt
def generate_relevant_data_csv(log_file_path, output_csv_path):
    #read the log file into a pandas DataFrame
    try:
        column_names = [
    "time", "SPH-part-total", "SPH-part-deactivated", "grav.point-masses", "total-mass",
    "total-kinetic-energy", "total-inner-energy", "total-momentum", "total-momentum[x]", "total-momentum[y]", "total-momentum[z]",
    "total-angular-mom", "total-angular-mom[x]", "total-angular-mom[y]", "total-angular-mom[z]",
    "barycenter-pos[x]", "barycenter-pos[y]", "barycenter-pos[z]",
    "barycenter-vel[x]", "barycenter-vel[y]", "barycenter-vel[z]"
    ]
        df = pd.read_csv(log_file_path, sep='\s+', comment='#', names=column_names)
        time = df['time']
        L_x = df['total-angular-mom[x]']
        L_y = df['total-angular-mom[y]']
        L_z = df['total-angular-mom[z]']
        L_tot = df['total-angular-mom']
        momentum_x = df['total-momentum[x]']
        momentum_y = df['total-momentum[y]']
        momentum_z = df['total-momentum[z]']
        total_momentum = df['total-momentum']
        E_kin = df['total-kinetic-energy']
        E_inner = df['total-inner-energy']
        E_tot = E_kin + E_inner
        csv_data = pd.DataFrame({
            'time': time,
            'E_kin': E_kin,
            'E_inner': E_inner,
            'E_tot': E_tot,
            'momentum_x': momentum_x,
            'momentum_y': momentum_y,
            'momentum_z': momentum_z,
            'total_momentum': total_momentum,
            'L_x': L_x,
            'L_y': L_y,
            'L_z': L_z,
            'L_tot': L_tot,
        })
    except Exception as e:
        print(f"Error reading log file: {e}")
        sys.exit(1)
    
    # Save the relevant data to a CSV file
    try:
        # Pretty format the CSV file with headers and index
        csv_data.to_csv(output_csv_path, index=False, float_format='%.16e') 
    except Exception as e:
        print(f"Error saving CSV file: {e}")
        sys.exit(1)

if __name__ == "__main__":
    log_file_path = sys.argv[1] if len(sys.argv) > 1 else 'conserved_quantities.log'
    output_csv_path = sys.argv[2] if len(sys.argv) > 2 else 'relevant_data.csv'
    generate_relevant_data_csv(log_file_path, output_csv_path)
    print(f"Relevant data saved to {output_csv_path}")

