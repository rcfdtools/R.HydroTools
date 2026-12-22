# Print a table or a shapefile table content in console as a Markdown table
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/qgis_print_formatted_table.py
# Running info: This script has to be run in QGIS Python Console (Tested in QGIS 3.44.6)
# Stop editing before run the script and make sure the layer or table is selected in the Layers panel
# Before run: Open OSGeo4W Shell and run python -m pip install tabulate

# Libraries
from qgis.core import QgsField, QgsVectorLayer
from tabulate import tabulate

layer = iface.activeLayer()
if layer:
    features = layer.getFeatures()
    field_names = [field.name() for field in layer.fields()]
    table_data = []

    for ft in features:
        table_data.append(ft.attributes())

    # Print the data as a "pretty" table
    print(tabulate(table_data, headers=field_names, tablefmt='markdown'))

else:
    print("No active vector layer or table selected.")