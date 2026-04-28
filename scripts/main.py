import geojson
import pandas as pd
from staging.staging import stg_federal_buildings,stg_private_buildings,stg_MD_VA_data
from Building_data_processing.prepare_data import combine,normalize
from Building_data_processing.station_location import nearest_stations,building_station
from Feature_calculation.centrality import calc_centralities
from gtfs_processing.gtfs_ingestion import loadstaticdata,link_info,link_info2
from gtfs_processing.gtfs_plotlinks import plot_nodes
from Vectorization.version_1 import land_use_shares,build_vector

# Load data
# Load station data
with open("src\Metro_Stations_Regional.geojson") as f:
        stationdata = geojson.load(f)

# Load Federal Buildings data
priv_data = pd.read_csv('src\Building_Data\Certificate_of_Occupancy_classified.csv')
fed_data = pd.read_csv('src\Building_Data\FRPP_classified.csv')
VA_MD_data = pd.read_csv('src/Building_Data/MD_VA_POI_classified.csv')

# Import source data
print("Import data")
federal_buildings_raw = stg_federal_buildings(fed_data)
private_buildings_raw = stg_private_buildings(priv_data)
VA_MD_raw = stg_MD_VA_data(VA_MD_data)

# Combine datasets
Full_data_raw = combine(federal_buildings_raw,private_buildings_raw,VA_MD_raw)
print("Normalize datasets")
fct_table,dim_address,dim_location,dim_usage = normalize(Full_data_raw)

print("Building fact table...")
fct_table2,buildings_radius_800,buildings_radius_400 = nearest_stations(stationdata,fct_table)

# GTFS Data
# Import GTFS data
print("Loading static GTFS data")
calendarDates,routes,shapes,stopTimes,stops,trips,parentstations = loadstaticdata()
print("Calculating links...")
linksDf,uniqueLinks,uniqueNodes = link_info2(stopTimes)

# Plot map
print("Printing maps")
uniqueLinks,uniqueStops = plot_nodes(uniqueLinks,stops)
print("Building Grouped Station Database pt1...")
grouped_stat_build = building_station(fct_table2,stops,parentstations)

# Calculate Centralities
print("Calculating Centralities...")
cent,average_rank_sorted,top_10_critical_stations = calc_centralities(stops,linksDf)

# Build Vector 1
landusesummary = land_use_shares()
print("Building Vector v1...")
vector1 = build_vector(landusesummary,cent)