import duckdb
import pandas as pd

def stg_private_buildings(data):
    con = duckdb.connect()
    con.register("data", data)

    private_buildings = con.execute(
    """    
        SELECT
            CAST(OBJECTID AS VARCHAR) AS Building_Id,
            CAST(string_split(ADDRESS,',')[1] AS VARCHAR) AS Building_Name,
            TRADING_AS AS Agency_Company,
            'DISTRICT OF COLUMBIA' AS State_name,
            'DISTRICT OF COLUMBIA' AS County_Name,
            'WASHINGTON' AS City,
            CAST(string_split(ADDRESS,',')[3] AS VARCHAR) AS Zipcode,
            LATITUDE AS Latitude ,
            LONGITUDE AS Longitude,
            CAST(CONCAT(LATITUDE,',',LONGITUDE) AS VARCHAR) AS Coordinate,
            'Private Use' AS Occupancy_Desc,
            'Building' AS Property_Type,
            CAST(OCCUPIED_SQ_FOOTAGE AS DOUBLE) AS sq_ft,
            CAST(LAND_USE_CATEGORY AS VARCHAR) AS Land_Use
            
        FROM data""").df()
    private_buildings.to_csv('src/Building_Data/stg_private_buildings.csv', index=False)
    return private_buildings

def stg_federal_buildings(data):
    con2 = duckdb.connect()
    con2.register("data", data)

    federal_buildings = con2.execute(

    """    
        SELECT
            CAST("Real Property Unique Identifier" AS VARCHAR)      AS Building_Id,
            "Installation Name"                                     AS Building_Name,
            "Reporting Agency"                                      AS Agency_Company,
            "State Name"                                            AS State_name,
            "County Name"                                           AS County_Name,
            "City Name"                                             AS City,
            CAST("Zip Code" AS VARCHAR)                             AS Zipcode,
            "Latitude"                                              AS Latitude,
            "Longitude"                                             AS Longitude,
            CAST(CONCAT("Latitude", ',', "Longitude") AS VARCHAR)   AS Coordinate,
            'Federal Activities'                                    AS Occupancy_Desc,
            "Real Property Type"                                    AS Property_Type,
            CAST(REPLACE("Square Feet", ',', '') AS DOUBLE) AS sq_ft,
            CAST(LAND_USE_CATEGORY AS VARCHAR)                                   AS Land_Use


        FROM data
        WHERE 
            "County Name" IN (
                'Washington',
                'DISTRICT OF COLUMBIA',
                'Loudoun',
                'Fairfax County',
                'Fairfax City',
                'Alexandria',
                'Arlington',
                'Prince George''s',
                'Prince George',
                'Montgomery')
        AND "Real Property Type" = 'Building'
        AND "Real Property Use" NOT IN (
            'All Other',
            'Other Institutional Uses')""").df()
    federal_buildings.to_csv('src/Building_Data/stg_federal_buildings.csv', index=False)
    return federal_buildings

def stg_MD_VA_data(data):
    con = duckdb.connect()
    con.register("data", data)

    MD_VA_data = con.execute(
    """    
        SELECT
            CAST(PLACEKEY AS VARCHAR) AS Building_Id,
            CAST(STREET_ADDRESS AS VARCHAR) AS Building_Name,
            LOCATION_NAME AS Agency_Company,
            REGION AS State_name,
            'UNKNOWN' AS County_Name,
            CITY AS City,
            CAST(POSTAL_CODE AS VARCHAR) AS Zipcode,
            LATITUDE AS Latitude ,
            LONGITUDE AS Longitude,
            CAST(CONCAT(LATITUDE,',',LONGITUDE) AS VARCHAR) AS Coordinate,
            'Private Use' AS Occupancy_Desc,
            'Building' AS Property_Type,
            CAST((WKT_AREA_SQ_METERS * 10.7639) AS DOUBLE) AS sq_ft,
            CAST(LAND_USE_CATEGORY AS VARCHAR) AS Land_Use
            
        FROM data""").df()
    MD_VA_data.to_csv('src/Building_Data/MD_VA_data.csv', index=False)
    return MD_VA_data