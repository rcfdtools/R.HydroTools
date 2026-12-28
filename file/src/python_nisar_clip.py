# Clip a .n5 NISAR GCOV or GUNW dataset with user extent coordinate limits
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nisar_clip.py
# https://github.com/rcfdtools/R.TSIG/tree/main/file/data/NISAR
# Running info: This script has to be run directly in Python Standalone
# Explore the .n5 file with https://www.hdfgroup.org/download-hdfview/
# Explore NISAR images and paths in https://worldview.earthdata.nasa.gov/
# May require adjust the java memory limit as follows
# C:\Users\R\AppData\Local\HDFView\app\HDFView.cfg
# [JavaOptions]
# java-options=-Xmx6144M

# Libraries
import rasterio
from rasterio.crs import CRS
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds, Window
import rioxarray as rxr
import os

# 1. File path and internal HDF5 dataset path (example: GCOV frequencyA HHHH)
nisar_product = 'GCOV' # ● GCOV or GUNW NISAR dataset product to process, used for the path assemble and the file export
date = '20261204' # ● NISAR capture date to set in exported file names
frequency = 'A' # ● Frequency to export: A (GCOV: 10 to 12 meters in Colombia South America. GUNW: 80 meters and 20 for Coherence Magnitude), B (GCOV: 80 meters in Colombia South America)
main_path = 'C:/Temp/' # ● Your local project directory
output_path = main_path+'clip' # ● Your local temporal output directory
os.makedirs(output_path, exist_ok=True)
h5_path = main_path+'NISAR_L2_PR_GCOV_037_083_D_086_4005_DHDH_A_20261204T232053_20261204T232129_P05036_N_F_J_001.h5' # ● Your NISAR file
#h5_path = main_path+'NISAR_L2_PR_GUNW_037_083_D_086_038_4000_SH_20261204T232053_20261204T232129_20261216T232054_20261216T232131_P05036_N_F_J_001.h5' # ● Your NISAR file
input_coords_epsg = 32618  # ● CRS of your entry clip bounding box coordinates, 32618 in Colombia
target_epsg = 32618 # ● Coordinate system in the .n5 NISAR file Example: WGS 84 / UTM zone 18N (or 4326 for Lat/Lon)
if nisar_product == 'GCOV':
    # ● GCOV vars to export
    vars_to_extract = ['HHHH', 'HVHV', 'numberOfLooks', 'rtcGammaToSigmaFactor']
else:
    # ● GUNW vars to export
    vars_to_extract = ['pixelOffsets/HH/alongTrackOffset', 'pixelOffsets/HH/correlationSurfacePeak',
                       'pixelOffsets/HH/slantRangeOffset', 'unwrappedInterferogram/HH/coherenceMagnitude',
                       'unwrappedInterferogram/HH/connectedComponents',
                       'unwrappedInterferogram/HH/ionospherePhaseScreen',
                       'unwrappedInterferogram/HH/ionospherePhaseScreenUncertainty',
                       'unwrappedInterferogram/HH/unwrappedPhase', 'unwrappedInterferogram/mask',
                       'wrappedInterferogram/HH/coherenceMagnitude',
                       'wrappedInterferogram/HH/wrappedInterferogram']

# 2. Define your desired EPSG and entry coordinate limits (min_x, min_y, max_x, max_y)
# QGIS extent: x_min(@geometry), y_min(@geometry), x_max(@geometry), y_max(@geometry)
min_x, min_y, max_x, max_y = 634218.4390992582, 599114.4549752565, 644135.6301104942 ,608535.7864359305 # ● (west, south, east, north)

# 3. Clip
for var_name in vars_to_extract:
    subdataset_path = f'/science/LSAR/{nisar_product}/grids/frequency{frequency}/{var_name}'
    uri = f'NETCDF:"{h5_path}":{subdataset_path}'

    with rasterio.open(uri) as src:
        # Set/assign the EPSG if missing or if overriding the native CRS metadata
        src_crs = src.crs if src.crs else CRS.from_epsg(target_epsg)

        # Reproject your entry bounding box into the raster's CRS if they differ
        if input_coords_epsg != src_crs.to_epsg():
            left, bottom, right, top = transform_bounds(
                CRS.from_epsg(input_coords_epsg),
                src_crs,
                min_x, min_y, max_x, max_y
            )
        else:
            left, bottom, right, top = min_x, min_y, max_x, max_y

        # Calculate the pixel window for the bounding box
        window = from_bounds(left, bottom, right, top, transform=src.transform)

        # Snap window to integer pixel boundaries and intersect with full image bounds
        window = window.round_offsets().round_lengths()
        window = window.intersection(Window(0, 0, src.width, src.height))

        # Read only the clipped subset into memory
        clipped_data = src.read(1, window=window)
        clipped_transform = src.window_transform(window)

        # Update metadata and write to a GeoTIFF with the explicit EPSG
        out_meta = src.meta.copy()
        out_meta.update({
            'driver': 'GTiff',
            'height': clipped_data.shape[0],
            'width': clipped_data.shape[1],
            'transform': clipped_transform,
            'crs': CRS.from_epsg(target_epsg)
        })
        var_name = var_name.replace('/', '_')
        with rasterio.open(output_path+f'/NISAR_{nisar_product}_{var_name}_{date}_clip.tif', 'w', **out_meta) as dst:
            dst.write(clipped_data, 1)