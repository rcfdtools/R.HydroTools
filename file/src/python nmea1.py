# Get a precise location from a capture .nmea file from a GNSS dual frequency GNSS
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/python_nmea_dual_frequency.py
# Works with single or doble GNSS frequency
# In Android Developer Options set Force full GNSS measurements
# In Android capture the GNSS location log file with Google GnssLogger App
# NMEA log viewer: https://gnsscalc.com/nmea

import pynmea2

best_fix = None
lowest_hdop = float('inf')
main_path = 'C:/Temp/RINEX/' # ● Your local project directory
input_file = main_path+"gnss_log_2027_01_01_11_36_52.nmea"

print(f'{'*'*36}\nNMEA Log File to precise Coordinate\n{'*'*36}')
with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
    for line in f:
        if line.startswith(('$GPGGA', '$GNGGA')):
            try:
                msg = pynmea2.parse(line)
                # Fix quality: 1=GPS, 2=DGPS, 4=RTK Fixed, 5=RTK Float
                if int(msg.gps_qual) > 0:
                    hdop = float(msg.horizontal_dil)
                    # Prioritize higher fix quality, then lower HDOP
                    if best_fix is None or (int(msg.gps_qual) >= int(best_fix.gps_qual) and hdop < lowest_hdop):
                        best_fix = msg
                        lowest_hdop = hdop
            except pynmea2.ParseError:
                continue

if best_fix:
    print(f"Latitude:  {best_fix.latitude:.8f}")
    print(f"Longitude: {best_fix.longitude:.8f}")
    print(f"Altitude:  {best_fix.altitude} {best_fix.altitude_units}")
    print(f"Quality:   {best_fix.gps_qual} | Satellites: {best_fix.num_sats} | HDOP: {lowest_hdop}")
else:
    print("\nNothing found with a minimum quality")