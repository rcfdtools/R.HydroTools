# Convert a .nmea file into coordinates eliminating duplicates
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nmea.py
# Works with single or doble GNSS frequency
# In Android Developer Options set Force full GNSS measurements
# In Android capture the GNSS location log file with Google GnssLogger App

import csv
from pynmeagps import NMEAReader, VALNONE, ERR_IGNORE
import statistics
from pathlib import Path

main_path = 'C:/Temp/RINEX/' # ● Your local project directory
input_file = main_path+"gnss_log_2027_01_01_11_36_52.nmea"
output_file = main_path+f'{Path(input_file).stem}.csv'

# Map NMEA GGA quality indicators to human-readable fix types
FIX_QUALITY = {
    0: "Invalid",
    1: "GPS Fix (SPS)",
    2: "DGPS / SBAS",
    3: "PPS Fix",
    4: "RTK Fixed",
    5: "RTK Float",
    6: "Dead Reckoning",
}

seen_coords = set()
rows = []

print(f'{'*'*30}\nNMEA Log File to Coordinates\n{'*'*30}')
with open(input_file, "rb") as stream:
    # validate=VALNONE skips checksum and message ID validation
    nmr = NMEAReader(stream, validate=VALNONE, quitonerror=ERR_IGNORE)

    for _, parsed_data in nmr:
        # GGA sentences contain lat, lon, elevation (alt), HDOP, and fix quality
        if parsed_data is not None and parsed_data.msgID == "GGA":
            # Skip invalid fixes (quality 0) or empty coordinates
            if parsed_data.quality == 0 or parsed_data.lat == "" or parsed_data.lon == "":
                continue

            lat = parsed_data.lat
            lon = parsed_data.lon
            alt = parsed_data.alt  # Orthometric height (MSL) in meters
            hdop = parsed_data.HDOP  # Horizontal Dilution of Precision
            fix_type = FIX_QUALITY.get(parsed_data.quality, f"Unknown ({parsed_data.quality})")
            num_sv = parsed_data.numSV  # Number of satellites used

            # Deduplicate based on (latitude, longitude, elevation)
            coord_key = (lat, lon, alt)
            if coord_key not in seen_coords:
                seen_coords.add(coord_key)
                rows.append([lat, lon, alt, hdop, fix_type, num_sv])

# Print statistical median values
lat_median = statistics.median(row[0] for row in rows)
lon_median = statistics.median(row[1] for row in rows)
alt_median = statistics.median(row[2] for row in rows)
print('\nQGIS: coordinate_median.txt\nLatitude,Longitude,Elevation')
print(f"{lat_median:.8f},{lon_median:.8f},{alt_median:.8f}")

# Export to CSV
with open(output_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "latitude",
        "longitude",
        "elevation_m",
        "hdop",
        "fix_quality",
        "satellites",
    ])
    writer.writerows(rows)

print(f"\nExported {len(rows)} unique points to {output_file}")