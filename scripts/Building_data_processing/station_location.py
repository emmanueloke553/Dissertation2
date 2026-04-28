
from google.cloud import bigquery
import geojson
import pandas as pd
from sklearn.neighbors import BallTree
import numpy as np
import duckdb

def nearest_stations(station_data,building_coords):


    rows = []
    for feature in station_data["features"]:
        row = feature["properties"].copy()
        row["longitude"], row["latitude"] = feature["geometry"]["coordinates"]
        rows.append(row)

    station_coords = pd.DataFrame(rows)

    # Add dist to nearest station to Building coords table, aswell as the station
    # Your data: cat_1 (references), cat_2 (queries)
    station_coords_np = np.radians(station_coords[["latitude", "longitude"]].values)
    building_coords_np = np.radians(building_coords[["Latitude", "Longitude"]].values)

    # Build BallTree (takes ~1s for 80k)
    tree = BallTree(station_coords_np, metric='haversine')

    # Query nearest (takes ~0.1s for 80k)
    distances, indices = tree.query(building_coords_np, k=1)

    results = pd.DataFrame({
        "nearest_index": indices[:, 0],
        "distance_km": distances[:, 0] * 6371
    })

    # Merge back to cat_2 with nearest info
    building_coords = building_coords.join(results)
    nearest_names = station_coords["NAME"].iloc[building_coords["nearest_index"].values].values
    building_coords["nearest_station"] = nearest_names

    # Filter builings_coords to just buildings within 800m of station
    filtered_buildings = building_coords[['Building_Id','Building_Name','sq_ft','distance_km','nearest_station',"Latitude", "Longitude","Land_Use"]]
    buildings_radius_800 = filtered_buildings[filtered_buildings['distance_km']<0.8]
    buildings_radius_400 = filtered_buildings[filtered_buildings['distance_km']<0.4]
    
    filtered_buildings.to_csv('src/station_data/filtered_buildings.csv', index=False)
    return filtered_buildings,buildings_radius_800,buildings_radius_400
    

def building_station(filtered_buildings,stops,parentstations):
    con = duckdb.connect()
    con.register("filtered_buildings", filtered_buildings)
    con.register("parentstations",parentstations)
    con.register("stop_data",stops)


    grouped_stat_build = con.execute(
        """
        WITH building_station_data AS
            (SELECT 
            fd.Building_Id,
            ps.parent_station AS nearest_stop,
            fd.sq_ft,
            fd.Land_Use
        FROM filtered_buildings AS fd
        LEFT JOIN parentstations AS ps
        ON fd.nearest_station = ps.stop_name),

            grouped_stat_pt AS
            (SELECT 
                nearest_stop AS station,
                SUM(sq_ft) AS sq_ft,
                Land_Use
            FROM building_station_data 
            GROUP BY nearest_stop,Land_Use
            ORDER BY nearest_stop)

        SELECT 
            gsp.sq_ft,
            gsp.Land_Use,
            sd.stop_id AS stop
        FROM (SELECT * FROM stop_data WHERE stop_id LIKE 'PF%') AS sd
        LEFT JOIN grouped_stat_pt AS gsp
        ON sd.parent_station=gsp.station
        """
    ).df()

    # Save both files to csv
    grouped_stat_build.to_csv('src/station_data/grouped_stat_build.csv', index=False)


    return grouped_stat_build