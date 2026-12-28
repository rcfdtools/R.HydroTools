# NISAR Land Roughness Map
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nisar_roughness_map.py
# Procedure:
# 0. Download the NISAR GCOV required data from https://search.asf.alaska.edu/
# 1. Execute the NISAR spatial clip and GeoTIFF conversion with https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nisar_clip.py
# 2. Run the current script python_nisar_roughness_map.py


import numpy as np
import xarray as xr

# 1. Load GCOV linear gamma-0 GeoTIFFs (requires rioxarray installed as engine)
main_path = 'C:/Temp/' # ● Your local project directory
date = '20260619' # ● NISAR capture date to set in exported file names
hh_lin = xr.open_dataarray(main_path+"NISAR_GCOV_HHHH_20260619_clip.tif", engine="rasterio").squeeze()
hv_lin = xr.open_dataarray(main_path+"NISAR_GCOV_HVHV_20260619_clip.tif", engine="rasterio").squeeze()

# Ensure grids align cleanly (in case of minor floating-point coordinate offsets)
hv_lin = hv_lin.reindex_like(hh_lin, method="nearest", tolerance=1e-5)

# Mask invalid/zero pixels before log transformation
hh_lin = hh_lin.where(hh_lin > 0)
hv_lin = hv_lin.where(hv_lin > 0)

# Light 3x3 linear speckle smoothing (GCOV is multi-looked, so 3x3 preserves detail)
hh_smooth = hh_lin.rolling(x=3, y=3, center=True, min_periods=1).mean()
hv_smooth = hv_lin.rolling(x=3, y=3, center=True, min_periods=1).mean()

# Convert linear gamma-0 power to decibels (dB)
hh_db = 10.0 * np.log10(hh_smooth)
hv_db = 10.0 * np.log10(hv_smooth)

# 2. Compute L-Band Roughness & Structural Indices
# Dual-pol cross-ratio (dB difference) -> isolates volume scattering vs. bare rough ground
cross_ratio_db = hv_db - hh_db

# Dual-pol Radar Vegetation Index (DpRVI approximation for HH/HV):
# Ranges ~0 (smooth bare surface) to ~1 (dense random volume)
dprvi_hh_hv = (4.0 * hv_smooth) / (hh_smooth + hv_smooth)

# Local macro-roughness (5x5 window spatial standard deviation of HH dB)
spatial_roughness = hh_db.rolling(x=5, y=5, center=True, min_periods=1).std()

# Continuous Land Roughness Map (in dB-equivalent scale, masking out dense volume)
# Suppresses forest canopy inflation so high values represent true ground/structural roughness
bare_weight = (1.0 - dprvi_hh_hv).clip(0.1, 1.0)
land_roughness_map = (hh_db * bare_weight) + (1.5 * spatial_roughness)
land_roughness_map.name = "land_roughness_index"

# 3. Detailed 8-Group Land Roughness & Cover Classification Map
classes = xr.full_like(hh_db, fill_value=0, dtype=np.uint8)

# Group 1: Calm Water / Flooded Smooth Flats (Specular reflection)
classes = xr.where(hh_db < -21.0, 1, classes)

# Group 2: Very Smooth Bare Soil / Sand / Asphalt (Low HH, very low depolarization)
classes = xr.where(
    (hh_db >= -21.0) & (hh_db < -15.5) & (dprvi_hh_hv < 0.25), 2, classes
)

# Group 3: Moderately Rough Soil / Tilled Fields (Medium HH, low depolarization)
classes = xr.where(
    (hh_db >= -15.5) & (hh_db < -10.5) & (dprvi_hh_hv < 0.35), 3, classes
)

# Group 4: Very Rough Bare Terrain / Cobbles / Scree (High HH, low-to-mid depolarization, high texture)
classes = xr.where(
    (hh_db >= -10.5) & (dprvi_hh_hv < 0.40) & (spatial_roughness >= 1.2), 4, classes
)

# Group 5: Sparse Grasslands / Herbaceous Crops (Low-to-mid HH, moderate depolarization)
classes = xr.where(
    (hh_db >= -17.0) & (hh_db < -11.5) & (dprvi_hh_hv >= 0.35), 5, classes
)

# Group 6: Shrubland / Woody Crops / Open Woodland (Mid HH, high depolarization)
classes = xr.where(
    (hh_db >= -11.5) & (hh_db < -8.0) & (dprvi_hh_hv >= 0.45), 6, classes
)

# Group 7: Dense Forest / High-Biomass Canopy (Strong HV volume scattering)
classes = xr.where(
    (hh_db >= -8.0) & (hv_db >= -14.5) & (dprvi_hh_hv >= 0.55), 7, classes
)

# Group 8: Urban / Built-up / Infrastructure (Extreme HH double-bounce, low HV/HH ratio)
classes = xr.where(
    (hh_db >= -5.5) & (cross_ratio_db < -10.5), 8, classes
)

# Re-apply original valid data mask
classes = classes.where(hh_db.notnull(), other=0)
classes.name = "detailed_land_classification"

# 4. Bundle into an xarray.Dataset and Export to GeoTIFF
ds = xr.Dataset({
    "hh_gamma0_db": hh_db,
    "hv_gamma0_db": hv_db,
    "dprvi_hh_hv": dprvi_hh_hv,
    "land_roughness_map": land_roughness_map,
    "classification_map": classes,
})

ds["classification_map"].attrs["legend"] = str({
    0: "NoData",
    1: "Calm Water / Smooth Specular",
    2: "Smooth Bare Soil / Pavement",
    3: "Moderately Rough / Tilled Soil",
    4: "Very Rough / Rocky Terrain",
    5: "Sparse Grass / Low Crops",
    6: "Shrubland / Open Woodland",
    7: "Dense Forest (Volume Scattering)",
    8: "Urban / Double-Bounce Structures",
})

# Export continuous roughness and discrete classification rasters
ds["land_roughness_map"].rio.to_raster(main_path+"NISAR_GCOV_Land_Roughness_"+date+".tif")
ds["classification_map"].rio.to_raster(main_path+"NISAR_GCOV_Land_Roughness_Class_"+date+".tif", dtype="uint8")