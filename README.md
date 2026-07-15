# Automated HDF5 Data Parser and 1D Profiler

A lightweight, automated Python data pipeline designed for extracting, parsing, and visualizing 1D radial distributions from hierarchical HDF5 datasets. This utility tool was specifically developed to streamline data processing workflows for the newer distributions of the ASCOT tracking code suite.

By replacing hardcoded variable dependencies with a dynamic CLI and robust metadata extraction, this tool enables seamless batch processing and continuous integration testing without manual script modifications.

## Core Features

* **Dynamic Metadata Extraction:** Automatically parses native HDF5 attributes (handling legacy byte-strings and missing keys) to generate human-readable labels.
* **Decoupled Architecture:** Separates I/O operations, data parsing, and visualization logic to maintain strict modularity.
* **Automated Output Generation:** Bypasses GUI blocking operations to automatically render and export high-resolution (300 DPI) visualizations to the local file system.
* **Production-Ready Logging:** Implements standard Python logging for execution traceability, replacing standard print statements.

## Installation

The script utilizes standard scientific computing libraries. Ensure your virtual environment has the following dependencies installed:

```bash
pip install numpy h5py matplotlib pytest
```

*Note: The `a5py` module is required to interact with ASCOT's specific data structures.*

## Usage

Execute the script via the command line interface, passing the target HDF5 data file as an argument:

```bash
python ionization_profile.py -i your_simulation_data.h5
```

The script will automatically parse the active markers, generate the profiles, and export the resulting plot to the `img/` directory.

## Testing

The repository includes a comprehensive unit testing suite using `pytest`. The tests utilize `unittest.mock` to simulate the HDF5 hierarchical structure in a temporary directory, ensuring the CI/CD pipeline runs instantly without the need to distribute heavy binary `.h5` files.

```bash
python -m pytest test_ionization_profile.py -v
```

## Visualization Output

Below is an example of the automated 1D radial profile generated directly from the raw simulation data.

![Automated Ionization Profile](img/ionization_profile.png)
