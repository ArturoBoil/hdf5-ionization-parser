import pytest
import h5py
import numpy as np
from unittest.mock import patch, MagicMock
from ionization_profile import get_injector_metadata, plot_radial_profiles

@pytest.fixture
def dummy_h5_file(tmp_path):
    """
    Generates a temporary, lightweight HDF5 file simulating the ASCOT structure.
    This avoids the need to distribute heavy .h5 files with the repository.
    """
    file_path = tmp_path / "test_mock.h5"
    
    with h5py.File(file_path, 'w') as f:
        marker_group = f.create_group('marker')
        
        # Case 1: Standard string description
        nbi1 = marker_group.create_group('NBI_1')
        nbi1.attrs['description'] = 'Standard_Injector'
        
        # Case 2: Byte string description (common legacy ASCOT format)
        nbi2 = marker_group.create_group('NBI_2')
        nbi2.attrs['description'] = b'Byte_Injector'
        
        # Case 3: Missing description (should fallback to internal ID)
        marker_group.create_group('NBI_3')
        
    return str(file_path)


def test_get_injector_metadata_valid(dummy_h5_file):
    """Verifies metadata extraction handles strings, bytes, and missing attributes correctly."""
    metadata = get_injector_metadata(dummy_h5_file)
    
    assert len(metadata) == 3
    assert metadata['NBI_1'] == 'Standard_Injector'
    assert metadata['NBI_2'] == 'Byte_Injector'
    assert metadata['NBI_3'] == 'NBI_3'


def test_get_injector_metadata_invalid_file():
    """Verifies the function gracefully handles non-existent files without crashing."""
    metadata = get_injector_metadata("fake_path/non_existent.h5")
    assert metadata == {}  # Should return an empty dictionary


@patch('ionization_profile.plt.show')
@patch('ionization_profile.Ascot')
def test_plot_radial_profiles(mock_ascot_class, mock_plt_show):
    """
    Tests the plotting logic using mocks. 
    This prevents the GUI from blocking the test execution and isolates 
    the test from the 'a5py' dependency.
    """
    # 1. Setup the mock Ascot object structure
    mock_h5_instance = MagicMock()
    mock_ascot_class.return_value = mock_h5_instance
    
    # 2. Mock the data dictionary returned by mrk = h5.data.marker.active.read()
    mock_marker_data = MagicMock()
    mock_marker_data.read.return_value = {
        'r': np.array([1.0, 1.5, 2.0]),
        'weight': np.array([0.5, 0.5, 1.0])
    }
    
    # 3. Inject the mock into the dynamic attribute path
    setattr(mock_h5_instance.data.marker, 'NBI_1', MagicMock())
    mock_h5_instance.data.marker.active = mock_marker_data
    
    # 4. Define mock metadata
    metadata = {'NBI_1': 'Standard_Injector'}
    
    # 5. Execute function
    plot_radial_profiles("dummy_path.h5", metadata)
    
    # 6. Assertions
    mock_ascot_class.assert_called_once_with("dummy_path.h5")
    mock_plt_show.assert_called_once()  # Proves the plot was generated and execution reached the end
