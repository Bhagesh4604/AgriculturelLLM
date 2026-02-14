import ee
import datetime

# Trigger GEE authentication
# Provide dummy/mock Google Earth Engine credentials setup instructions
# 1. Install gcloud CLI and run: gcloud auth application-default login
# 2. Run: earthengine authenticate
# 3. For this mock setup, we will use a try-except block to initialize.

try:
    ee.Initialize()
except Exception as e:
    print(f"GEE Initialization failed: {e}")
    print("Using Mock Data for Satellite Analysis. Please authenticate GEE for real data.")

def get_ndvi(geojson_polygon):
    """
    Fetches Sentinel-2 imagery for the past year and calculates average NDVI.
    """
    try:
        # Convert GeoJSON to GEE Geometry
        roi = ee.Geometry.Polygon(geojson_polygon['coordinates'])

        # Time range: Past 1 year
        end_date = datetime.datetime.now()
        start_date = end_date - datetime.timedelta(days=365)

        # Sentinel-2 collection
        s2 = ee.ImageCollection('COPERNICUS/S2_SR') \
            .filterBounds(roi) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))

        def add_ndvi(image):
            ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
            return image.addBands(ndvi)

        with_ndvi = s2.map(add_ndvi)
        
        # Calculate mean NDVI over the collection and region
        mean_ndvi_image = with_ndvi.select('NDVI').mean()
        
        # Reduce region to get a single value
        ndvi_value = mean_ndvi_image.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=roi,
            scale=10,
            maxPixels=1e9
        ).get('NDVI')

        ndvi = ndvi_value.getInfo()
        
        if ndvi is None:
            return 0.0

        return ndvi

    except Exception as e:
        print(f"Error in GEE analysis: {e}")
        # Return dummy NDVI for testing if GEE fails (e.g., auth issues)
        return 0.45

def calculate_carbon_score(ndvi, acres):
    """
    Calculates Carbon Credit Score based on biomass growth (proxy: NDVI) and farm size.
    Simple formula: Score = NDVI * Acres * 10 (Scaling factor)
    """
    if ndvi < 0.2:
        return 0 # Barren land / Water
    
    score = ndvi * acres * 10
    return round(score, 2)
