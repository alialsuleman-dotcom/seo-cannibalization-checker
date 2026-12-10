import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def run(path):
    df = pd.read_csv(path).dropna(subset=['url'])
    df['title'] = df['title'].fillna('')
    df['content'] = df['content'].fillna('')
    vec = TfidfVectorizer()
    mat = vec.fit_transform(df['title'] + ' ' + df['content'])
    print(cosine_similarity(mat))
