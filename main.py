import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def run(path):
    df = pd.read_csv(path)
    vec = TfidfVectorizer()
    mat = vec.fit_transform(df['content'])
    print(cosine_similarity(mat))
