# QGIS class range number into a field value
# https://github.com/rcfdtools
# Running info: This script has to be loaded in QGIS into a Field Calculator function
# Call the function as: class_range_eval("your_value_field")

from qgis.core import *
from qgis.gui import *

@qgsfunction(group='rcfdtools', referenced_columns=[])
def class_range_eval(value):
  cut_value = [2104.38577042, 8565.51423253, 18263.3741091, 65618.9256689]
  j = 1
  for i in cut_value:
    if value <= i:
      return j
    j += 1