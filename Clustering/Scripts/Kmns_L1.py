# python Clustering\Scripts\Kmns_L1.py

from sklearn.metrics import pairwise_distances_argmin_min
from sklearn.base import BaseEstimator, ClusterMixin
from sklearn.utils import check_random_state
import numpy as np
import pandas as pd

# Import Data
from Preprocessing.build_vector import Vector_scaled, clustered_stations

class KMeansCustom(BaseEstimator, ClusterMixin):
    def __init__(self, n_clusters=8, max_iter=300, tol=1e-4, random_state=None, metric='manhattan'):
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state
        self.metric = metric

    def fit(self, X):
        random_state = check_random_state(self.random_state)
        n_samples = X.shape[0]

        # Initialize centroids
        centroids = X[random_state.choice(n_samples, self.n_clusters, replace=False)]

        for i in range(self.max_iter):
            # Assign labels based on closest centroid
            labels, _ = pairwise_distances_argmin_min(X, centroids, metric=self.metric)

            # Calculate new centroids
            new_centroids = np.array([X[labels == j].mean(axis=0) for j in range(self.n_clusters)])

            # Check for convergence
            if np.all(np.linalg.norm(new_centroids - centroids, axis=1) < self.tol):
                break

            centroids = new_centroids

        self.cluster_centers_ = centroids
        self.labels_ = labels
        return self
    
clustered_stations = pd.DataFrame(clustered_stations)

kmeans_custom = KMeansCustom(n_clusters=8, random_state=42, metric='manhattan')
kmeans_custom.fit(Vector_scaled)
clustered_stations['predicted_cluster_kmeans'] = kmeans_custom.labels_
clustered_stations.to_csv('Clustering/Results/kmeans_L1.csv',index=False)