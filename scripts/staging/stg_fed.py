import duckdb
import pandas as pd
con = duckdb.connect()

federal_buildings = con.execute(

"""    WITH source AS(
        SELECT * FROM read_csv_auto('my_file.csv')
    )

    SELECT
        DISTINCT CAST(`Real Property Unique Identifier` AS STRING) AS Building_Id,
        `Installation Name` AS Building_Name,
        `Reporting Agency` AS Agency_Company,
        `State Name` AS State_name,
        `County Name` AS County_Name,
        `City Name` AS City,
        CAST(`Zip Code` AS STRING) AS Zipcode,
        `Latitude` AS Latitude,
        `Longitude` AS Longitude,
        CAST(CONCAT(`Latitude`,',',`Longitude`) AS STRING) AS Coordinate,
        'Federal Activities' AS Occupancy_Desc,
        `Real Property Type` AS Property_Type,
        CAST(`Real Property Use` AS STRING) AS Property_Use,
        CAST(NULL AS STRING) AS Building_Code_Use,
        CAST(NULL AS STRING) AS Zoning_Use,
        CAST(NULL AS STRING) AS Zoning_General_Use,
        CAST(`Square Feet` AS FLOAT64) AS sq_ft


    FROM source
    WHERE 
        `County Name` IN (
            'Washington',
            "DISTRICT OF COLUMBIA",
            'Loudoun',
            'Fairfax County',
            'Fairfax City',
            'Alexandria',
            'Arlington',
            "Prince George's",
            "Prince George",
            'Montgomery')
    AND `Real Property Type` = 'Building'
    AND NOT `Real Property Use` IN (
        'All Other',
        'Other Institutional Uses')""").df()



