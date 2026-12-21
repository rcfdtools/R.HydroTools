# Eval contour type (0-secondary, 1-main) into a Field value
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/qgis_contour_type.py
# Running info: This script has to be loaded in QGIS into a Field Calculator function
# Call the function as: contour_type("ELEV", 100)

from qgis.core import *
from qgis.gui import *

@qgsfunction(group='rcftools', referenced_columns=[])
def contour_type(elevation, main_interval):
    if elevation % main_interval:
        ctype = 0
    else:
        ctype = 1
    return ctype
