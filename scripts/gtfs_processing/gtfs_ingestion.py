import pandas as pd
from datetime import datetime
import numpy as np

def loadstaticdata():
    # loading the static data
    calendarDates = pd.read_csv('src/GTFS/static/calendar_dates.txt')
    calendarDates.to_csv('src/GTFS/static/calendar_dates.csv',index=False)

    routes = pd.read_csv('src/GTFS/static/routes.txt')
    routes.to_csv('src/GTFS/static/routes.csv',index=False)

    shapes = pd.read_csv('src/GTFS/static/shapes.txt')
    shapes.to_csv('src/GTFS/static/shapes.csv',index=False)

    stopTimes= pd.read_csv('src/GTFS/static/stop_times.txt')
    stopTimes.to_csv('src/GTFS/static/stop_times.csv',index=False)

    stops = pd.read_csv('src/GTFS/static/stops.txt')
    stops.to_csv('src/GTFS/static/stops.csv',index=False)

    trips = pd.read_csv('src/GTFS/static/trips.txt')
    trips.to_csv('src/GTFS/static/trips.csv',index=False)

    parentstations = pd.read_csv('src/GTFS/static/parentstations_final.csv', header=0)
    #parentstations.columns = parentstations.iloc[0]
    parentstations.to_csv('src/GTFS/static/parentstations_check.csv',index=False)

    # Make parentstations dataset, a list of each parent stations ID and name
    #parentstations = stops.groupby('parent_station')
    #parentstations = parentstations.first().reset_index()
    #parentstations['parent_station'] = parentstations['parent_station'].astype(str).str.split(',').str[0]
    #parentstations['parent_station'] = parentstations['parent_station'].astype(str).str.split(' -').str[0]
    #parentstations = parentstations[['parent_station','stop_name']]

    #parentstations.to_csv('src/GTFS/static/parentstations.csv',index=False)

    # converting the arrival and departure times to datetime timedeltas
    stopTimes['arrival_time'] = pd.to_timedelta(stopTimes['arrival_time'])
    stopTimes['departure_time'] = pd.to_timedelta(stopTimes['departure_time'])

    # dwell time calculation
    stopTimes['dwell_time'] = stopTimes['departure_time'] - stopTimes['arrival_time']
    stopTimes['dwell_time'] = stopTimes['dwell_time'].dt.total_seconds()

    return calendarDates,routes,shapes,stopTimes,stops,trips,parentstations

def link_info(stopTimes):

    # generating the link information and saving it to a csv file
    links = []
    for i in range(len(stopTimes) - 1):
        if stopTimes.loc[i, 'trip_id'] == stopTimes.loc[i + 1, 'trip_id']:
            start_stop = stopTimes.loc[i, 'stop_id']
            end_stop = stopTimes.loc[i + 1, 'stop_id']
            start_sequence = stopTimes.loc[i, 'stop_sequence']
            end_sequence = stopTimes.loc[i + 1, 'stop_sequence']
            length = stopTimes.loc[i + 1, 'shape_dist_traveled'] - stopTimes.loc[i, 'shape_dist_traveled']

            # Calculate time difference in minutes
            start_time = stopTimes.loc[i, 'departure_time']
            end_time = stopTimes.loc[i + 1, 'arrival_time']
            scheduled_time_taken = (end_time - start_time).total_seconds() / 60 

            links.append({
                'trip_id': stopTimes.loc[i, 'trip_id'],
                'start_stop': start_stop,
                'end_stop': end_stop,
                'start_sequence': start_sequence,
                'end_sequence': end_sequence,
                'length': length,
                'scheduled_time_taken [mins]': scheduled_time_taken,
                'expected_speed [km/h]': length / (scheduled_time_taken / 60),
                'start_time': start_time,
                'end_time': end_time
            })

    linksDf = pd.DataFrame(links)
    linksDf.to_csv('src/GTFS/static/links.csv', index=False)


    # filtering the unique links
    uniqueLinks = linksDf.drop_duplicates(subset=['start_stop', 'end_stop'])[['start_stop', 'end_stop','start_sequence', 'end_sequence', 'length']]
    uniqueLinks.reset_index(drop=True, inplace=True)

    # unique nodes and average dwell time
    uniqueNodes = stopTimes.drop_duplicates(subset=['stop_id'])[['stop_id']]
    uniqueNodes.reset_index(drop=True, inplace=True)
    uniqueNodes['average_dwell_time [mins]'] = stopTimes.groupby('stop_id')['dwell_time'].mean() / 60

    # iterating across the unique links to calculate the averages of the link data

    for index, row in uniqueLinks.iterrows():
        link = linksDf[(linksDf['start_stop'] == row['start_stop']) & (linksDf['end_stop'] == row['end_stop'])]

        mean_speed = link['expected_speed [km/h]'].mean()
        covariance_speed = link['expected_speed [km/h]'].std() / mean_speed
        buffer_speed = link['expected_speed [km/h]'].quantile(0.95) - link['expected_speed [km/h]'].quantile(0.5)

        mean_time = link['scheduled_time_taken [mins]'].mean()
        covariance_time = link['scheduled_time_taken [mins]'].std() / mean_time
        buffer_time = link['scheduled_time_taken [mins]'].quantile(0.95) - link['scheduled_time_taken [mins]'].quantile(0.5)

        uniqueLinks.loc[index, 'mean_speed [km/h]'] = mean_speed
        uniqueLinks.loc[index, 'covariance_speed [%]'] = covariance_speed
        uniqueLinks.loc[index, 'buffer_speed [km/h]'] = buffer_speed
        uniqueLinks.loc[index, 'mean_time [mins]'] = mean_time
        uniqueLinks.loc[index, 'covariance_time [%]'] = covariance_time
        uniqueLinks.loc[index, 'buffer_time [mins]'] = buffer_time

        # calculating the mean headway between trips
        trips = stopTimes[(stopTimes['stop_id'] == row['end_stop']) & (stopTimes['stop_sequence'] == row['end_sequence'])].copy()
        headways = trips['departure_time'].diff().dt.total_seconds().dropna().abs() / 60

        if not headways.empty:
            mean_headway = headways.mean()
            covariance_headway = headways.std() / mean_headway if mean_headway else 0
            buffer_headway = headways.quantile(0.95) - headways.quantile(0.5)
            uniqueLinks.loc[index, 'mean_headway [mins]'] = mean_headway
            uniqueLinks.loc[index, 'covariance_headway [%]'] = covariance_headway
            uniqueLinks.loc[index, 'buffer_headway [mins]'] = buffer_headway
        else:
            uniqueLinks.loc[index, 'mean_headway [mins]'] = None
            uniqueLinks.loc[index, 'covariance_headway [%]'] = None
            uniqueLinks.loc[index, 'buffer_headway [mins]'] = None

    uniqueLinks.to_csv('src/GTFS/static/unique_links.csv', index=False)

    return linksDf,uniqueLinks,uniqueNodes

def link_info2(stopTimes):
    st = stopTimes.sort_values(['trip_id', 'stop_sequence']).reset_index(drop=True)

    # ✅ Shift instead of row-by-row loop
    same_trip = st['trip_id'] == st['trip_id'].shift(-1)

    links = pd.DataFrame({
        'trip_id':                st.loc[same_trip, 'trip_id'].values,
        'start_stop':             st.loc[same_trip, 'stop_id'].values,
        'end_stop':               st['stop_id'].shift(-1).loc[same_trip].values,
        'start_sequence':         st.loc[same_trip, 'stop_sequence'].values,
        'end_sequence':           st['stop_sequence'].shift(-1).loc[same_trip].values,
        'length':                (st['shape_dist_traveled'].shift(-1) - st['shape_dist_traveled']).loc[same_trip].values,
        'start_time':             st.loc[same_trip, 'departure_time'].values,
        'end_time':               st['arrival_time'].shift(-1).loc[same_trip].values,
    })

    links['scheduled_time_taken [mins]'] = (
        (links['end_time'] - links['start_time']).dt.total_seconds() / 60
    )
    links['expected_speed [km/h]'] = links['length'] / (links['scheduled_time_taken [mins]'] / 60)

    links.to_csv('src/GTFS/static/links.csv', index=False)

    # ✅ Compute all link stats in one groupby — no per-row filtering
    grp = links.groupby(['start_stop', 'end_stop'])

    link_stats = grp.agg(
        mean_speed    =('expected_speed [km/h]',      'mean'),
        std_speed     =('expected_speed [km/h]',      'std'),
        p50_speed     =('expected_speed [km/h]',      lambda x: x.quantile(0.5)),
        p95_speed     =('expected_speed [km/h]',      lambda x: x.quantile(0.95)),
        mean_time     =('scheduled_time_taken [mins]','mean'),
        std_time      =('scheduled_time_taken [mins]','std'),
        p50_time      =('scheduled_time_taken [mins]',lambda x: x.quantile(0.5)),
        p95_time      =('scheduled_time_taken [mins]',lambda x: x.quantile(0.95)),
        length        =('length',                     'first'),
        start_sequence=('start_sequence',             'first'),
        end_sequence  =('end_sequence',               'first'),
    ).reset_index()

    link_stats['covariance_speed [%]']  = link_stats['std_speed']  / link_stats['mean_speed']
    link_stats['buffer_speed [km/h]']   = link_stats['p95_speed']  - link_stats['p50_speed']
    link_stats['covariance_time [%]']   = link_stats['std_time']   / link_stats['mean_time']
    link_stats['buffer_time [mins]']    = link_stats['p95_time']   - link_stats['p50_time']

    link_stats = link_stats.drop(columns=['std_speed','p50_speed','p95_speed','std_time','p50_time','p95_time'])
    link_stats = link_stats.rename(columns={'mean_speed': 'mean_speed [km/h]',
                                            'mean_time':  'mean_time [mins]'})

    # ✅ Headways via groupby + diff — no per-link loop
    dep = st.sort_values(['stop_id', 'stop_sequence', 'departure_time'])
    dep['headway_mins'] = (
        dep.groupby(['stop_id', 'stop_sequence'])['departure_time']
        .diff().dt.total_seconds().abs() / 60
    )

    hw = dep.groupby(['stop_id', 'stop_sequence'])['headway_mins'].agg(
        mean_headway     ='mean',
        std_headway      ='std',
        p50_headway      =lambda x: x.quantile(0.5),
        p95_headway      =lambda x: x.quantile(0.95),
    ).reset_index().rename(columns={'stop_id': 'end_stop', 'stop_sequence': 'end_sequence'})

    hw['covariance_headway [%]'] = hw['std_headway'] / hw['mean_headway']
    hw['buffer_headway [mins]']  = hw['p95_headway'] - hw['p50_headway']
    hw = hw.drop(columns=['std_headway', 'p50_headway', 'p95_headway'])
    hw = hw.rename(columns={'mean_headway': 'mean_headway [mins]'})

    uniqueLinks = link_stats.merge(hw, on=['end_stop', 'end_sequence'], how='left')
    uniqueLinks.to_csv('src/GTFS/static/unique_links.csv', index=False)

    # ✅ .map() for safe index-independent alignment
    uniqueNodes = st.drop_duplicates(subset=['stop_id'])[['stop_id']].reset_index(drop=True)
    dwell_means = st.groupby('stop_id')['dwell_time'].mean() / 60
    uniqueNodes['average_dwell_time [mins]'] = uniqueNodes['stop_id'].map(dwell_means)

    return links, uniqueLinks, uniqueNodes

