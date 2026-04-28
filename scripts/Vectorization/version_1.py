import pandas as pd
import duckdb

def land_use_shares():
    con = duckdb.connect()

    landusesummary = con.execute(
        """
        WITH landuseprops AS (
            SELECT 
                stop,
                sq_ft,
                100.0 * sq_ft / SUM(sq_ft) OVER (PARTITION BY stop) AS land_use_share,
                Land_Use
            FROM read_csv_auto('src/station_data/grouped_stat_build.csv'))
            
        SELECT
            stop,
            MAX(CASE WHEN Land_Use = 'Office'                     THEN sq_ft END) AS Office_sq,
            MAX(CASE WHEN Land_Use = 'Industrial & Storage'       THEN sq_ft END) AS Industry_sq,
            MAX(CASE WHEN Land_Use = 'Education'                  THEN sq_ft END) AS Education_sq,
            MAX(CASE WHEN Land_Use = 'Non-Demand Generating'      THEN sq_ft END) AS NDG_sq,
            MAX(CASE WHEN Land_Use = 'Leisure & Culture'          THEN sq_ft END) AS L_C_sq,
            MAX(CASE WHEN Land_Use = 'Retail & Commercial'        THEN sq_ft END) AS Commerce_sq,
            MAX(CASE WHEN Land_Use = 'Residential (Low Density)'  THEN sq_ft END) AS Low_Resi_sq,
            MAX(CASE WHEN Land_Use = 'Residential (High Density)' THEN sq_ft END) AS High_Resi_sq,
            MAX(CASE WHEN Land_Use = 'Civic & Institutional'      THEN sq_ft END) AS civic_sq,
            MAX(CASE WHEN Land_Use = 'Healthcare'                 THEN sq_ft END) AS Healthcare_sq,
            MAX(CASE WHEN Land_Use = 'Unclassified'               THEN sq_ft END) AS Unclassified_sq,
            MAX(CASE WHEN Land_Use = 'Food & Drink'               THEN sq_ft END) AS F_D_sq,
            MAX(CASE WHEN Land_Use = 'Major POI'               THEN sq_ft END) AS POI_sq
        FROM landuseprops
        GROUP BY stop""").df()

    return landusesummary

def build_vector(landusesummary,betweenness_cent_sorted):
# Build Final vector per station as a dataframe where each row contains all the info for each station
# Columns are:(Land_use sq ft) Office_sq,Industry_sq,Education_sq,NDG_sq,L_C_sq,Commerce_sq,Low_Resi_sq
# (Centrality)
    con = duckdb.connect()
    con.register("landusesummary", landusesummary)
    con.register("betweenness_cent_sorted", betweenness_cent_sorted)
    vector_v1 = con.execute(
        """COPY(
            SELECT 
                LU.stop,
                LU.Office_sq,LU.Industry_sq,LU.Education_sq,LU.NDG_sq,LU.L_C_sq,LU.Commerce_sq,
                LU.Low_Resi_sq,LU.High_Resi_sq,LU.civic_sq,LU.Healthcare_sq,LU.Unclassified_sq,LU.F_D_sq,LU.POI_sq
                BC.degree_cent,BC.closeness_cent,BC.betweenness_cent,BC.eigenvector_cent

            FROM landusesummary AS LU
            LEFT JOIN betweenness_cent_sorted AS BC ON BC.ID=LU.stop)
        TO 'plots/vectors/vector_v1.csv' (FORMAT CSV, HEADER true)"""
    ).df()
    return None