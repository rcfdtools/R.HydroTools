<div align="center"><img alt="rcfdtools" src="https://github.com/rcfdtools/rcfdtools/blob/main/file/graph/rcfdtools.svg" width="260px"></div>


# NASA-ISRO Synthetic Aperture Radar Analysis

[NISAR](https://science.nasa.gov/mission/nisar/) is an active Earth-observing radar satellite jointly developed by NASA and the Indian Space Research Organisation (ISRO), launched on July 30, 2025. ( [English training](https://www.earthdata.nasa.gov/learn/trainings/harnessing-nisar-next-generation-radar-observations-earth-applications) / [Spanish training](https://www.earthdata.nasa.gov/es/learn/trainings/nisar-nuevas-observaciones-de-radar-para-aplicaciones-terrestres))

<div align="center"><img alt="rcfdtools" src="file/graph/NISAR.jpg" width="60%"><sub><br>NISAR Satellite Signals (Generated with Gemini)</sub></div><br>

📦Sample: [Laguna de Fúquene - Colombia - South America](https://github.com/rcfdtools/R.HydroTools/blob/main/tool/NISAR/file/data/LagunaFuqueneColombia/LagunaFuqueneColombia.zip)

Datasets used in sample:
* <sub>NISAR_L2_PR_GCOV_023_083_D_086_4005_DHDH_A_20260619T232055_20260619T232129_P05023_N_F_J_001.n5</sub>
* <sub>NISAR_L2_PR_GCOV_037_083_D_086_4005_DHDH_A_20261204T232053_20261204T232129_P05036_N_F_J_001.n5</sub>
* <sub>NISAR_L2_PR_GUNW_033_083_D_086_034_2000_SH_20261017T232051_20261017T232129_20261029T232051_20261029T232129_P05036_N_F_J_001.h5</sub>
* <sub>NISAR_L2_PR_GUNW_037_083_D_086_038_4000_SH_20261204T232053_20261204T232129_20261216T232054_20261216T232131_P05036_N_F_J_001</sub>


## 0. General Information


### Choose the Right GCOV Subdataset

GCOV files contain covariance matrix elements inside science/LSAR/GCOV/grids/frequencyA (and frequencyB if available). Pick the diagonal intensity terms—not the off-diagonal complex cross-products (HHHH, HVHV, VVVV):

* HHHH or VVVV (Co-polarization): Best for detecting surface water/flooding (strong negative dB drop) and urban/man-made structures (strong positive dB spike due to double-bounce scattering).
* HVHV (Cross-polarization): Best for tracking forest degradation, crop growth, or biomass changes (sensitive to volume scattering from vegetation).


### Handle NoData & Zero Values

GCOV rasters often have 0 or NaN values around the image borders (layover/shadow masks or swath edges). Dividing by 0 or taking log10(0) will produce inf or -inf pixels that break your color stretch.

Clean Expression: To prevent division-by-zero errors directly inside the Raster Calculator, mask out zero or negative pixels using a conditional multiplier: _(("Newer_GCOV@1" > 0) AND ("Older_GCOV@1" > 0)) * (10 * log10("Newer_GCOV@1" / "Older_GCOV@1"))_


### Interpret and Style the Output

* How to Read Values. Values near 0 dB indicate no change. A +3 dB change means radar backscatter power doubled in the newer image, while -3 dB means it halved.
* Symbology: Open Layer Properties > Symbology, set Render Type to Singleband pseudocolor, and apply a diverging color ramp (such as RdBu or BrBG) centered at 0 (e.g., Min -5, Max +5) to clearly highlight backscatter increases versus decreases.
* Speckle Reduction (Optional). SAR images naturally contain grainy speckle noise. If the difference map looks noisy, run GDAL > Raster analysis > Sieve or apply a Median Filter (via SAGA or GRASS in the Processing Toolbox) before or after calculating the ratio.


## 1. NISAR Difference Map

This procedure calculates the difference between two different GCOV dataset dates and allows to identify e.g., water bodies, eutrophication or general loss or gain changes.  

0. From a polygon layer extract the layer extent into a CRS 4326. _Processing Toolbox / Layer Tools / Extract Layer Extent_

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_GoogleSatellite.jpg" width="100%"><sub><br>Laguna de Fúquene - Colombia (Google Satellite)</sub></div><br>

1. Download two or multiple different date datasets in .h5 format from https://search.asf.alaska.edu/ with the follow parameters:

* Area of interest / Import file (shapefile)
* Product filters / Science Product: NISAR (GCOV are already the covariance matrix corrected)
* Product filters / Product Configuration: Production

2. Clip the GCOV .n5 files to a specific limit with [python_nisar_clip.py](https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nisar_clip.py) or export and clip manually the frequencyA/HVHV or HHHH in both dates to GeoTIFF images as _Older_GCOV_HVHV.tif_ and _Newer_GCOV_HVHV.tif_

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_GCOV_HVHV_20260619_clip.jpg" width="100%"><sub><br>NISAR_GCOV_HVHV_20260619_clip.tif</sub></div><br>
<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_GCOV_HVHV_20261204_clip.jpg" width="100%"><sub><br>NISAR_GCOV_HVHV_20261204_clip.tif</sub></div><br>

3. Calculate the differences between two dates with Log-Ratio Calculation (converting to decibels) in Raster Calculator and save as _NISAR_GCOV_HVHV_Clip_Difference.tif_

General expression (dB):
```
(("Newer_GCOV_HVHV@1" > 0) AND ("Older_GCOV_HVHV@1" > 0)) * (10 * log10("Newer_GCOV_HVHV@1" / "Older_GCOV_HVHV@1"))
```

Sample (dB):
```
(("NISAR_GCOV_HHHH_20261204_Clip@1"> 0) AND ("NISAR_GCOV_HHHH_20260619_Clip@1" > 0)) * (10 * log10("NISAR_GCOV_HHHH_20261204_Clip@1"/"NISAR_GCOV_HHHH_20260619_Clip@1"))
```

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_Difference.jpg" width="100%"><sub><br>NISAR Difference (2026/06/19 & 2026/12/04)</sub></div><br>

4. Binarization with Raster Calculator (>2 or >3 or user value)

Binary (_NISAR_GCOV_HVHV_Clip_Binary.tif_):
```
if("NISAR_GCOV_HVHV_Clip_Difference@1" >= 3 OR "NISAR_GCOV_HVHV_Clip_Difference@1" <= -3, 1, 0) 
```

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_Binary.jpg" width="100%"><sub><br>NISAR Difference Binary (2026/06/19 & 2026/12/04)</sub></div><br>

Binary signed (_NISAR_GCOV_HVHV_Clip_Binary_Signed.tif_):
```
if("NISAR_GCOV_HVHV_Clip_Difference@1" >= 3, 1, if( "NISAR_GCOV_HVHV_Clip_Difference@1" <= -3, -1, 0))
```

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_Binary_Signed.jpg" width="100%"><sub><br>NISAR Difference Binary Signed (2026/06/19 & 2026/12/04)</sub></div><br>

5. Convert the Float Binary map values into an Integers map values with _GDAL / Raster Conversion / Translate_ (convert format, set Int16 in Advanced Parameters), save as NISAR_GCOV_HVHV_Clip_Binary_Signed_Integer.tif

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_Binary_Signed_Integer.jpg" width="100%"><sub><br>NISAR Difference Binary Signed Integer (2026/06/19 & 2026/12/04)</sub></div><br>

6. Dissolve isolated pixels with _GDAL / Raster Analysis / Sieve_ (e.g., Threshold: 64), save as NISAR_GCOV_HVHV_Clip_Binary_Signed_Integer_Sieve64.tif

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_Binary_Signed_Integer_Sieve64.jpg" width="100%"><sub><br>NISAR Difference Binary Signed Integer Sieve 64 (2026/06/19 & 2026/12/04)</sub></div><br>

7. With _Raster Analysis / Raster Layer Unique Values Report_, get the pixel count for the binary and the signed binary raster

8. With _GDAL / Raster Conversion / Polygonize (raster to vector)_, get the difference polygons and with the _Vector Edit Mode_, delete all the external areas around the water body.

> Complementary: changes between dates can be performed through a raster composite with _GDAL / Raster Miscellaneous / Build Virtual Raster_ (Place each input file into a separated band).


## 2. NISAR Water Bodies from GUNW Connected Components

Water bodies bondaries also can be interpreted from the NISAR GUNW Unwrapped Interferogram HH Connected Components:

0. Download and clip the GUNW .n5 files to a specific limit with [python_nisar_clip.py](https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nisar_clip.py)

1. _GDAL / Raster Analysis / Sieve_ (Threshold: 50), for e.g. _NISAR_GUNW_unwrappedInterferogram_HH_connectedComponents_20261017_clip.tif_

2. _GDAL / Raster Conversion / Polygonize (raster to vector)_ for the Sieve raster map

3. _Vector Geometry / Simplify (Distance Douglas-Peucker: 80 meters or the raster resolution)_ the polygon vector layer

4. _Vector Geometry / Smooth (Iterations: 10, Offset: 0.25, Maximum node angle: 180)_ the simplified polygon layer

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_GUNW_unwrappedInterferogram_HH_connectedComponents_20261017_clip.jpg" width="100%"><sub><br>NISAR GUNW Unwrapped Interferogram HH Connected Components (20261017)</sub></div><br>

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_GUNW_unwrappedInterferogram_HH_connectedComponents_20261204_clip.jpg" width="100%"><sub><br>NISAR GUNW Unwrapped Interferogram HH Connected Components (20261204)</sub></div><br>


## 3. NISAR Land Roughness Map

A NISAR Land Roughness Map is a specialized geospatial visualization generated from radar data captured by the NASA-ISRO Synthetic Aperture Radar (NISAR) satellite, showing the physical texture, structural complexity, and micro-topography of Earth's surface. Unlike standard optical satellite imagery that takes photographs using sunlight, NISAR actively bounces microwave signals off the ground to measure how "smooth" or "bumpy" a landscape is—even through thick clouds, dense forest canopies, and total darkness.

**How It Works**

* **Radar Backscatter**. NISAR transmits microwave pulses toward Earth and measures the strength of the signal that bounces back (known as backscatter). Smooth surfaces—like calm water, paved roads, or flat desert sand—deflect radar signals away from the satellite, appearing dark on the map. Rough surfaces—like dense forests, urban buildings, plowed soil, or jagged lava flows—scatter the signal in many directions, returning a strong reflection that appears bright.
* **Dual-Frequency Wavelengths**. NISAR is the first satellite mission to simultaneously use two different radar frequencies: NASA’s L-band (~24 cm wavelength) and ISRO’s S-band (~9.4 cm wavelength). Because longer wavelengths interact with larger objects (like tree trunks and boulders) while shorter wavelengths bounce off smaller features (like leaves and crop stalks), combining both creates a multi-scale profile of surface roughness.
* **Quantitative Measurement**. In scientific and agricultural applications, researchers use NISAR’s polarimetric data (such as Geocoded Polarimetric Covariance, or GCOV) to calculate Root Mean Square Height (\(H_{rms}\))—a precise metric of soil surface roughness measured down to fractions of a centimeter.

**Key Applications**

* **Agriculture & Soil Moisture**. Separating surface texture from water content is critical for tracking soil moisture. Roughness maps allow hydrologists and farmers to monitor tillage practices, crop growth stages, and irrigation needs.
* **Flood & Disaster Mapping**. Because standing floodwater creates a smooth, mirror-like surface compared to the rough terrain around it, comparing before-and-after backscatter maps highlights flooded areas beneath cloud cover.
* **Forests & Biomass**. Measuring the structural complexity of vegetation helps scientists estimate forest density, track deforestation, and monitor global carbon storage.
* **Geology & Hazards**. Roughness changes help identify fresh landslide debris, volcanic lava flows, and shifts in sea ice age or thickness.

0. From Python, clip the GUNW .n5 files to a specific limit with [python_nisar_clip.py](https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nisar_clip.py)

1. From Python, execute the script [python_nisar_roughness_map.py](https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nisar_roughness_map.py)

3. In QGIS, load the _NISAR_GCOV_Land_Roughness_YYYYMMDD.tif_ and _NISAR_GCOV_Land_Roughness_Class_YYYYMMDD.tif_. The class values correspond to:

<div align="center">

|  Class  | Classification                    | Validation                                                           |
|:-------:|:----------------------------------|:---------------------------------------------------------------------|
|    0    | NoData                            |                                                                      |
|    1    | Calm Water / Smooth Specular      | hh_db < -21.0                                                        |
|    2    | Smooth Bare Soil / Pavement       | (hh_db >= -21.0) & (hh_db < -15.5) & (dprvi_hh_hv < 0.25)            |
|    3    | Moderately Rough / Tilled Soil    | (hh_db >= -15.5) & (hh_db < -10.5) & (dprvi_hh_hv < 0.35)            |
|    4    | Very Rough / Rocky Terrain        | (hh_db >= -10.5) & (dprvi_hh_hv < 0.40) & (spatial_roughness >= 1.2) |
|    5    | Sparse Grass / Low Crops          | (hh_db >= -17.0) & (hh_db < -11.5) & (dprvi_hh_hv >= 0.35)           |
|    6    | Shrubland / Open Woodland         | (hh_db >= -11.5) & (hh_db < -8.0) & (dprvi_hh_hv >= 0.45)            |
|    7    | Dense Forest (Volume Scattering)  | (hh_db >= -8.0) & (hv_db >= -14.5) & (dprvi_hh_hv >= 0.55)           |
|    8    | Urban / Double-Bounce Structures  | (hh_db >= -5.5) & (cross_ratio_db < -10.5)                           |

</div>

4.  _GDAL / Raster Analysis / Sieve_ (Threshold: 64) over the two results maps integrated isolated pixels into the main identified areas. Save as _NISAR_GCOV_Land_Roughness_Class_Sieve64_20260619.tif_

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_GCOV_Land_Roughness_20260619_clip.jpg" width="100%"><sub><br>NISAR GCOV Land Roughness (20260619)</sub></div><br>

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_GCOV_Land_Roughness_Class_20260619_clip.jpg" width="100%"><sub><br>NISAR GCOV Land Roughness Class (20260619)</sub></div><br>

<div align="center"><img alt="rcfdtools" src="file/graph/QGIS_NISAR_GCOV_Land_Roughness_Class_Sieve64_20260619_clip.jpg" width="100%"><sub><br>NISAR GCOV Land Roughness Class Sieve 64 (20260619)</sub></div><br>


## References

* https://www.earthdata.nasa.gov/data/projects/arset
* https://www.earthdata.nasa.gov/es/learn/trainings/nisar-nuevas-observaciones-de-radar-para-aplicaciones-terrestres
* https://www.earthdata.nasa.gov/learn/trainings/harnessing-nisar-next-generation-radar-observations-earth-applications
* Why NISAR is the Most Important Earth Observation Mission Ever https://www.youtube.com/watch?v=QTIr9Qv3wEo
* How Radar Satellites See through Clouds (Synthetic Aperture Radar Explained) https://www.youtube.com/watch?v=zMsCyEAOrh0
* https://www.earthdata.nasa.gov/learn/tutorials/work-nisar-sample-data
* https://nisar-docs.asf.alaska.edu/using-qgis/
* https://bhoonidhi.nrsc.gov.in/
* https://worldview.earthdata.nasa.gov/
* [NASA - SAR Vegetation Indices](https://earthdata.nasa.gov/s3fs-public/2025-04/SAR_VegIndices_1page_new.pdf)


### Licencia, cláusulas y condiciones de uso

_R.HydroTools es de uso libre para fines académicos, conoce nuestra [licencia, cláusulas, condiciones de uso](../../LICENSE.md) y como referenciar los contenidos publicados en este repositorio._

_¡Encontraste útil este repositorio!, apoya su difusión marcando este repositorio con una ⭐ o síguenos dando clic en el botón Follow de [r.cfdtools](https://github.com/rcfdtools) en GitHub._

| [:house: Inicio](../../README.md) | [:beginner: Ayuda / Colabora](https://github.com/rcfdtools/R.HydroTools/discussions/1) |
|------------------------------------------------------------------|-------------------------------------------------------------------------------|
