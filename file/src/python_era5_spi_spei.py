# SPI & SPEI index calculation using ERA5 datasets with the climate_indices library
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_era5_spi_spei.py
# Running info: This script has to be run directly in Python Standalone
# Sample data: https://github.com/rcfdtools/R.TSIG/tree/main/file/data/ERA5
# Required variables: 'tp' (total precipitation) and 'pev' (potential evaporation)
# ERA5 World >>  https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels-monthly-means
# ERA5 Land >> https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means
# https://gmd.copernicus.org/articles/17/7083/2024/
# https://pypi.org/project/climate-indices/
# https://pyet.readthedocs.io/en/latest/
# https://www.nature.com/articles/s41597-025-04896-y
# https://drought.emergency.copernicus.eu/data/factsheets/factsheet_spi.pdf

'''
*************************************
General information
*************************************

ERA5 monthly data (reanalysis-era5-single-levels-monthly-means) stores precipitation (tp) and potential evaporation (pev) in meters per day (monthly averaged daily values). Note that in ERA5, downward fluxes are positive and upward fluxes are negative, meaning pev is stored as negative values and must be inverted (-pev) before calculating the water balance (P - PET).

To calculate SPI (Standardized Precipitation Index) and SPEI (Standardized Precipitation Evapotranspiration Index) from ERA5 data in Python, the cleanest and most reliable approach is using xarray alongside the climate-indices or spei libraries.

Download ERA5 monthly averaged data on single levels from the Copernicus Climate Data Store (CDS) covering at least 30 years (the standard baseline for climate indices).

You will need:

1. Total precipitation (tp): In ERA5 monthly averaged reanalysis, tp is reported in meters.
2. Potential evaporation (pev): Reported in meters.

(Note: ERA5 also provides a pev variable directly, though climate researchers often calculate PET via Thornthwaite or Penman-Monteith from temperature/radiation to avoid ERA5's specific open-water/vegetation assumptions.)

*************************************
Time Scales (Accumulation Periods)
*************************************
SPI is calculated over rolling windows of time (e.g., SPI-1, SPI-3, SPI-12) to measure how precipitation deficits affect different water systems:

• 1 to 3 Months (Short-Term). Reflects immediate soil moisture, snowpack, and crop stress during the growing season.
• 3 to 9 Months (Medium-Term). Shows seasonal precipitation trends and early impacts on agriculture and streamflows.
• 12 to 48 Months (Long-Term). Ties to deeper hydrological patterns, including reservoir storage and groundwater levels.

*************************************
Intensity Scale (The Resulting Score)
*************************************
The resulting SPI number represents standard deviations from the historical average, where 0 is normal:

SPI Score	Condition	What It Means
+2.0 or more	Extremely Wet	Severe precipitation surplus
+1.0 to +1.99	Moderately to Very Wet	Above-normal moisture
-0.99 to +0.99	Near Normal	Typical historical precipitation
-1.0 to -1.49	Moderate Drought	Early signs of dry conditions; drought officially begins at -1.0
-1.5 to -1.99	Severe Drought	Significant impacts on agriculture and water supply
-2.0 or less	Extreme Drought	Rare, severe precipitation deficit
'''

# Libraries
#pip install "climate-indices>=3.2.0" xarray netCDF4 dask
import xarray as xr
from climate_indices import spi, spei, compute
from climate_indices.vocabulary import Distribution

# Main directory and time scales
output_folder = 'C:/Temp/'
case_study_name = 'Colombia'
time_scales = [1, 3, 6, 12, 24, 48]

# 1. Load ERA5 monthly averaged reanalysis NetCDF file
ds = xr.open_dataset(output_folder + "ERA5_land_monthly_climatological_var_010dd_pev_tp_Colombia.nc")

# Rename time coordinate if ERA5 uses 'valid_time' (common in newer CDS downloads)
if "valid_time" in ds.coords:
    ds = ds.rename({"valid_time": "time"})

# 2. Convert ERA5 units from meters/day to millimeters/month
days_in_month = ds["time"].dt.days_in_month

# Total precipitation in mm/month
precip_mm = ds["tp"] * 1000.0 * days_in_month
precip_mm.attrs["units"] = "mm"

# Potential evapotranspiration in mm/month (flip sign because ERA5 pev is negative)
pet_mm = (-ds["pev"]) * 1000.0 * days_in_month
pet_mm.attrs["units"] = "mm"

# 3. Ensure time is the first dimension and chunk spatially for Dask/gridded speed
precip_mm = precip_mm.transpose("time", ...).chunk({"time": -1, "latitude": 50, "longitude": 50})
pet_mm = pet_mm.transpose("time", ...).chunk({"time": -1, "latitude": 50, "longitude": 50})

for scale in time_scales:
    print(f'Processing time scale: {scale}')

    # 4. Calculate n-month SPI (SPI-n) using Gamma distribution
    spi_v = spi(
        precip_mm,
        scale=scale,
        distribution=Distribution.gamma,
        #distribution=Distribution.pearson,
        calibration_year_initial=1991,
        calibration_year_final=2020,
    )

    # 5. Calculate n-month SPEI (SPEI-n) using Pearson Type III distribution
    spei_v = spei(
        precips_mm=precip_mm,
        pet_mm=pet_mm,
        scale=scale,
        distribution=Distribution.pearson,
        calibration_year_initial=1991,
        calibration_year_final=2020,
    )

    # 6. Save results to NetCDF
    out_ds = xr.Dataset({f'spi{scale}': spi_v, f'spei{scale}': spei_v})
    out_ds.to_netcdf(f'{output_folder}era5_spi{scale}_spei{scale}_{case_study_name}.nc')
    del spi_v, spei_v


'''
Key ERA5 Caveats to Watch For: 
• Pre-computed ERA5–Drought Dataset. Before running heavy global grids yourself, note that Copernicus CDS now publishes an official ERA5–Drought dataset containing pre-computed SPI and SPEI at 1, 3, 6, 12, 24, 36, and 48-month scales.
• Alternative PET Calculation. If you only downloaded ERA5 2m_temperature (t2m) instead of pev, you can compute Thornthwaite PET first using climate_indices.compute.pet(temperature_celsius, latitude_degrees, data_start_year) or use xclim, which includes built-in water budget and Penman-Monteith/Hargreaves/McGuinness-Bordne (MB05) PET functions.
• ERA5 vs. ERA5-Land Accumulation. Monthly averaged ERA5 (reanalysis-era5-single-levels-monthly-means) reports daily means (requiring multiplication by days_in_month), whereas ERA5-Land monthly data already reports accumulated monthly totals.
'''