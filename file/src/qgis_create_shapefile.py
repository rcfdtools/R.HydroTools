# Create a Shapefile e.g., including a point feature in a specified coordinate
# https://github.com/rcfdtools/R.HydroTools/blob/main/file/src/qgis_create_shapefile.py
# Running info: This script has to be run in QGIS Python Console

import qgis

output_path = 'C:/Temp/newshapefile.shp' # Specify your desired output path and layer
crs = QgsCoordinateReferenceSystem('EPSG:9377') # 4326: WGS84, 9377: MAGNA-SIRGAS 2018 / Origen-Nacional
fields = QgsFields()
fields.append(QgsField('ID', QVariant.Int))
fields.append(QgsField('Name', QVariant.String))
fields.append(QgsField('Value', QVariant.Double))
# Geometry type can be QgsWkbTypes.Point, QgsWkbTypes.LineString, or QgsWkbTypes.Polygon
writer = QgsVectorFileWriter(output_path, 'UTF-8', fields, QgsWkbTypes.Point, crs, 'ESRI Shapefile')
if writer.hasError() != QgsVectorFileWriter.NoError:
    print(f'Error creating shapefile: {writer.hasError()}')
    #exit()
feat = QgsFeature()
feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(5000000, 2000000)))
feat.setAttributes([1,'GIS Point', 2025])
writer.addFeature(feat)
iface.addVectorLayer(output_path, '', 'ogr')
del writer