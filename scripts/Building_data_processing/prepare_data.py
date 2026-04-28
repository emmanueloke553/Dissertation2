import pandas as pd
import duckdb

def combine(fed_data,priv_data,VA_MD_data):
    con = duckdb.connect()
    con.register("fed_data", fed_data)
    con.register("priv_data", priv_data)
    con.register("VA_MD_data", VA_MD_data)
    full_data = con.execute(
        """SELECT * FROM fed_data
        UNION ALL BY NAME
        SELECT * FROM priv_data
        UNION ALL BY NAME
        SELECT * FROM VA_MD_data"""
    ).df()
    full_data.to_csv('src/station_data/buildings_raw_full.csv', index=False)
    return full_data
    
# Denormalize Federal data table

def normalize(data):
    con = duckdb.connect()
    con.register("data", data)

    fct = con.execute(
        """SELECT 
            Building_Id,
            Building_Name,
            Latitude,
            Longitude,
            sq_ft,
            Land_Use
        FROM data"""
    ).df()

    dim_address = con.execute(
        """SELECT 
            Building_Id,
            Building_Name,
            Agency_Company,
            State_name,
            County_Name,
            City,
            Zipcode
        FROM data"""
    ).df()

    dim_location = con.execute(
        """SELECT 
            Building_Id,
            Building_Name,
            Latitude,
            Longitude
        FROM data"""
    ).df()

    dim_usage = con.execute(
        """SELECT 
            Building_Id,
            Occupancy_Desc,
            Property_Type,
            Land_Use
        FROM data"""
    ).df()
    fct.to_csv('src/station_data/buildings_raw.csv', index=False)
    return fct,dim_address,dim_location,dim_usage