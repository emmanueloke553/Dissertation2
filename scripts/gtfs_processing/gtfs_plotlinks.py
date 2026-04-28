import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go

uniqueLinks = pd.read_csv('src/GTFS/static/unique_links.csv')
stops = pd.read_csv('src/GTFS/static/stops.csv')

def plot_nodes(uniqueLinks,stops):
    # add the start stops and end stops latitudes and longitudes under the columns start_lat, start_lon, end_lat, end_lon

    uniqueStops = stops[stops['stop_id'].isin(uniqueLinks['start_stop']) | stops['stop_id'].isin(uniqueLinks['end_stop'])]
    uniqueStops.reset_index(drop=True, inplace=True)
    uniqueStops = uniqueStops[['stop_id', 'stop_lat', 'stop_lon']]
    uniqueStops.columns = ['start_stop', 'start_lat', 'start_lon']

    # plot the stops and links
    plt.figure(figsize=(10, 10))
    ax = plt.gca()

    # Set background to transparent
    ax.set_facecolor('none')
    plt.gcf().patch.set_facecolor('none')

    # Plot all stops
    plt.scatter(uniqueStops['start_lon'], uniqueStops['start_lat'], color='navy', label='Stops')

    # Generate a colormap for the links
    colors = plt.cm.rainbow(np.linspace(0, 1, len(uniqueLinks)))

    # Create a dictionary for faster lookup of stop coordinates
    stop_coords = uniqueStops.set_index('start_stop')[['start_lon', 'start_lat']].to_dict('index')

    # Plot the links between stops
    for i, row in uniqueLinks.iterrows():
        start_stop = row['start_stop']
        end_stop = row['end_stop']
        if start_stop in stop_coords and end_stop in stop_coords:
            start_lon = stop_coords[start_stop]['start_lon']
            start_lat = stop_coords[start_stop]['start_lat']
            end_lon = stop_coords[end_stop]['start_lon']
            end_lat = stop_coords[end_stop]['start_lat']
            plt.plot([start_lon, end_lon], [start_lat, end_lat], color=colors[i], alpha=0.7)

    plt.axis('off')
    plt.tight_layout()
    plt.grid(False)  # Remove grid

    # save the plot with transparent background
    plt.savefig('plots/stops_and_links.svg', transparent=True)

    # adding the start stops and end stops latitudes and longitudes under the columns start_lat, start_lon, end_lat, end_lon to uniqueLinks
    # Create a mapping from stop_id to coordinates
    stop_to_coords = uniqueStops.set_index('start_stop').to_dict()

    # Use map function to add coordinates to uniqueLinks
    uniqueLinks['start_lat'] = uniqueLinks['start_stop'].map(stop_to_coords['start_lat'])
    uniqueLinks['start_lon'] = uniqueLinks['start_stop'].map(stop_to_coords['start_lon'])
    uniqueLinks['end_lat'] = uniqueLinks['end_stop'].map(stop_to_coords['start_lat'])
    uniqueLinks['end_lon'] = uniqueLinks['end_stop'].map(stop_to_coords['start_lon'])



    # plot the links using uniqueLinks
    plt.figure(figsize=(20, 20))

    # plotting the links
    for i, row in uniqueLinks.iterrows():
        start_lon = row['start_lon']
        start_lat = row['start_lat']
        end_lon = row['end_lon']
        end_lat = row['end_lat']
        
        plt.plot([start_lon, end_lon], [start_lat, end_lat], color='blue', alpha=0.7)


    plt.xlabel('Longitude')
    plt.ylabel('Latitude')
    plt.title('Washington Metro Links')
    plt.grid(True)
    #plt.show()
    #plt.close()

    #print("Save to csv")
    # saving the uniqueLinks with the coordinates to a csv file
    #uniqueLinks.to_csv('src/GTFS/static/unique_links_with_coordinates.csv', index=False)
    # saving the uniqueStops with the coordinates to a csv file
    #uniqueStops.to_csv('src/GTFS/static/unique_stops_with_coordinates.csv', index=False)

    return uniqueLinks,uniqueStops

