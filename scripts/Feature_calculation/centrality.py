# Calculate Centralities

import networkx as nx
import pandas as pd

def calc_centralities(stops,links):
    #Obtain dictionary of station ids and name
    dict_stations = dict(zip(stops['stop_id'], stops['stop_name']))

    network = nx.Graph()
    network.add_nodes_from(stops['stop_id'])
    network.add_edges_from(list(zip(links['start_stop'], links['end_stop'])))

    # ✅ Compute all centralities first
    degree_cent      = nx.degree_centrality(network)
    closeness_cent   = nx.closeness_centrality(network)
    betweenness_cent = nx.betweenness_centrality(network)
    eigenvector_cent = nx.eigenvector_centrality(network, max_iter=1000)

    # ✅ Build DataFrame from node list, mapping each centrality by key
    cent = pd.DataFrame({'ID': list(network.nodes())})
    cent['Names']           = cent['ID'].map(dict_stations)
    cent['degree_cent']     = cent['ID'].map(degree_cent)       
    cent['closeness_cent']  = cent['ID'].map(closeness_cent)    
    cent['betweenness_cent']= cent['ID'].map(betweenness_cent)  
    cent['eigenvector_cent']= cent['ID'].map(eigenvector_cent)  
    # Create Degree Centralities Table (sorted by highest to lowest)

    cent['degree_rank'] = cent['degree_cent'].rank(ascending=False, method='min')

    # Closeness Centralities Table (sorted by highest to lowest)

    cent['closeness_rank'] = cent['closeness_cent'].rank(ascending=False, method='min')

    # Betweenness Centralities Table (sorted by highest to lowest)

    cent['betweenness_rank'] = cent['betweenness_cent'].rank(ascending=False, method='min')

    # Eigenvector Centralities Table (sorted by highest to lowest)

    cent['eigenvector_rank'] = cent['eigenvector_cent'].rank(ascending=False, method='min')

    # Calculate average position by finding mean of ranks of each table

    cent['average_rank'] = cent[['degree_rank', 'closeness_rank', 'betweenness_rank', 'eigenvector_rank']].mean(axis=1)

    # Sort the stations by average rank

    average_rank_sorted = cent.sort_values(by='average_rank').reset_index(drop=True)

    # List the ten most critical stations according to the metric

    top_10_critical_stations = average_rank_sorted.head(10)
    top_10_critical_stations.to_csv('src/GTFS/static/top_10_critical_stations.csv', index=False)

    # Save centralities table
    cent.to_csv('src/station_data/centralities.csv', index=False)

    return cent,average_rank_sorted,top_10_critical_stations