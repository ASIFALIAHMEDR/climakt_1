# baseline_job.py
import ee
import json
import rasterio
import numpy as np
from datetime import datetime
from urllib.parse import urljoin
import boto3
import os
from shapely.geometry import shape
from time import sleep

# initialize Earth Engine
ee.Initialize()

def get_ndvi_time_series(geom_geojson, start='2020-01-01', end='2025-12-31'):
    geom = ee.Geometry(geom_geojson)
    s2 = ee.ImageCollection('COPERNICUS/S2_SR') \
        .filterBounds(geom) \
        .filterDate(start, end) \
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 40))

    def add_ndvi(image):
        ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
        return image.addBands(ndvi).select(['NDVI']).copyProperties(image, ['system:time_start'])

    s2_ndvi = s2.map(add_ndvi).select('NDVI')

    # reduce to monthly mean
    months = ee.List.sequence(1,12)
    def monthly_mean(m):
        month = ee.Number(m).int()
        filtered = s2_ndvi.filter(ee.Filter.calendarRange(month, month, 'month')).filterDate(start, end)
        mean = filtered.mean().set('month', month)
        return mean

    # safer approach: iterate by month/year across period (omitted for brevity)
    # use sampling: reduceRegion for each image then aggregate in Python
    samples = s2_ndvi.map(lambda img: img.reduceRegion(ee.Reducer.mean(), geom, 10)).getInfo()
    # WARNING: small snippet; production should page requests and handle failures

    return samples

def calculate_baseline(farm_id, geom_geojson):
    ndvi_ts = get_ndvi_time_series(geom_geojson)
    # convert to numpy, fill gaps, compute mean/trend/std
    values = [s.get('NDVI') for s in ndvi_ts if s and s.get('NDVI') is not None]
    arr = np.array(values, dtype=float)
    ndvi_mean = float(np.nanmean(arr))
    ndvi_std = float(np.nanstd(arr))
    # compute a simple linear trend (placeholder)
    # In production, use statsmodels OLS on (time -> NDVI)
    ndvi_trend = 0.0
    # store to DB via HTTP to Express API or directly via psycopg2
    return {
        'farm_id': farm_id,
        'ndvi_mean': ndvi_mean,
        'ndvi_std': ndvi_std,
        'ndvi_trend': ndvi_trend,
        'evidence': {}
    }

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--farm-id', required=True)
    parser.add_argument('--geom', required=True)  # JSON string of geojson
    args = parser.parse_args()
    geom = json.loads(args.geom)
    baseline = calculate_baseline(args.farm_id, geom)
    print(json.dumps(baseline))
    # POST baseline to API: requests.post(...)
