import os
import argparse
import logging
import h5py
import numpy as np
import matplotlib.pyplot as plt
from a5py import Ascot

# Configure standard logging format
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def parse_arguments():
    """Parses command-line arguments for the script."""
    parser = argparse.ArgumentParser(description="Automated 1D Radial Ionization Profile Plotter for ASCOT NBI data.")
    parser.add_argument('-i', '--input', type=str, required=True, help="Path to the ASCOT HDF5 file.")
    return parser.parse_args()

def get_injector_metadata(filepath: str) -> dict:
    """Extracts internal IDs and human-readable descriptions from the HDF5 marker metadata."""
    metadata = {}
    logging.info(f"Scanning injectors in {filepath}")
    
    try:
        with h5py.File(filepath, 'r') as f:
            if 'marker' not in f:
                logging.warning("No 'marker' group found in the provided HDF5 file.")
                return metadata
                
            marker_ids = list(f['marker'].keys())
            
            for marker_id in marker_ids:
                name = marker_id
                try:
                    # ASCOT stores the label as 'description' in the attributes
                    val = f['marker'][marker_id].attrs.get('description', None)
                    if val is not None:
                        # Decode byte strings if present (e.g., b'ADAS_ND' -> 'ADAS_ND')
                        if isinstance(val, bytes): 
                            val = val.decode('utf-8')
                        val_str = str(val).strip()
                        if val_str:
                            name = val_str
                except Exception as e:
                    logging.debug(f"Could not parse description for {marker_id}: {e}")
                    
                metadata[marker_id] = name
                
    except OSError as e:
        logging.error(f"Failed to open file {filepath}: {e}")
        return metadata
        
    logging.info(f"Found {len(metadata)} valid injectors.")
    for k, v in metadata.items():
        logging.info(f"   - Internal ID: {k} -> Label: '{v}'")
        
    return metadata

def plot_radial_profiles(filepath: str, metadata: dict):
    """Reads active marker data and plots the 1D radial ionization profiles."""
    try:
        h5 = Ascot(filepath)
    except Exception as e:
        logging.error(f"Failed to initialize Ascot object: {e}")
        return

    plt.figure(figsize=(10, 6))
    logging.info("Generating 1D Profiles...")
    
    for marker_id, label in metadata.items():
        try:
            # Dynamically activate the marker block based on ID
            getattr(h5.data.marker, marker_id).activate()
            mrk = h5.data.marker.active.read()
            
            if 'r' not in mrk or len(mrk['r']) == 0:
                logging.warning(f"Skipping '{label}' (No particle data found).")
                continue
                
            r = np.array(mrk['r'])
            w = np.array(mrk.get('weight', np.ones(len(r))))
            
            plt.hist(r, bins=100, weights=w, histtype='step', linewidth=2.5, label=label)
            logging.info(f"Successfully plotted: {label} ({len(r)} markers)")
            
        except AttributeError as e:
            logging.error(f"Attribute error accessing data for {marker_id}: {e}")
        except Exception as e:
            logging.error(f"Unexpected runtime error processing {marker_id}: {e}")

    # Plot formatting
    plt.title('NBI Radial Ionization Profile', fontsize=14, fontweight='bold')
    plt.xlabel('R [m]', fontsize=12)
    plt.ylabel('Ionization Rate [ions/s]', fontsize=12)
    plt.legend(loc='upper right', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    
    # Saving automatization
    output_dir = 'img'
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'ionization_profile.png')
    
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    logging.info(f"Plot successfully saved to {output_path}")
     

def main():
    args = parse_arguments()
    metadata = get_injector_metadata(args.input)
    
    if metadata:
        plot_radial_profiles(args.input, metadata)
    else:
        logging.error("Execution aborted. No valid metadata extracted.")

if __name__ == '__main__':
    main()
