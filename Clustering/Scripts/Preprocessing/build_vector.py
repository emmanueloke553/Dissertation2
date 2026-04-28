# python Clustering\Scripts\Preprocessing\build_vector.py
import pandas as pd
from sklearn.preprocessing import StandardScaler

Vector = pd.read_csv('plots/vectors/vector_v1.csv')
# Preprocess the Data
# Fill na with 0
Vector = Vector.fillna(0)
clustered_stations = pd.DataFrame(Vector['stop'])
Vector_raw = Vector[['Office_sq','Industry_sq','Education_sq','NDG_sq','L_C_sq','Commerce_sq',
                     'Low_Resi_sq','High_Resi_sq','civic_sq','Healthcare_sq','Unclassified_sq','F_D_sq'
                     ,'degree_cent','closeness_cent','betweenness_cent','eigenvector_cent']]

# Scale vector
scaler = StandardScaler()
Vector_scaled = scaler.fit_transform(Vector_raw)

clustered_stations.to_csv('Clustering/src/clustered_stations.csv',index=False)