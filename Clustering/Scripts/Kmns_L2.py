# Import Required Libraries
# python Clustering\Scripts\Kmns_L2.py

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import pandas as pd

# Import Data
from Preprocessing.build_vector import Vector_scaled, clustered_stations

#clustered_stations = pd.read_csv('Clustering/src/clustered_stations.csv')

clustered_stations = pd.DataFrame(clustered_stations)

# Apply K-means Clustering
kmeans = KMeans(n_clusters=8, random_state=42)
clustered_stations['predicted_cluster_kmeans'] = kmeans.fit_predict(Vector_scaled)

clustered_stations.to_csv('Clustering/Results/kmeans_L2.csv',index=False)