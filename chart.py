import pandas as pd
import seaborn as sns

import matplotlib.pyplot as plt

df = pd.read_csv("paper/ablation-1.csv")

counts = df["Category"].value_counts().sort_values(ascending=False)


plt.figure(figsize=(10, 5))

sns.barplot(x=counts.index, y=counts.values)

plt.show()
