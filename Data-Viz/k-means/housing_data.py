import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
from sklearn.model_selection import train_test_split
from sklearn import preprocessing
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

home_data = pd.read_csv('housing.csv', usecols = ['longitude', 'latitude', 'median_house_value'])
home_data.head()

X_train, X_test, y_train, y_test = train_test_split(home_data[['latitude', 'longitude']], home_data[['median_house_value']], test_size=0.33, random_state=0)
X_train_norm = preprocessing.normalize(X_train)
X_test_norm = preprocessing.normalize(X_test)
scores = []
fits = []
K = range(2, 8)
for k in K:
    model = KMeans(n_clusters = k, random_state = 0, n_init='auto')
    fits.append(model.fit(X_train_norm))
    scores.append(silhouette_score(X_train_norm, model.labels_, metric='euclidean'))
# sns.boxplot(x = kmeans.labels_, y = y_train['median_house_value'])
# sns.lineplot(x = K, y = scores)

sns.scatterplot(x=X_train['longitude'], y=X_train['latitude'], hue=fits[3].labels_)
plt.savefig("scatter_plot.png", dpi=300,)