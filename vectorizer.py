from sklearn.feature_extraction.text import TfidfVectorizer

vectorizer = TfidfVectorizer(stop_words="english")

def vectorize(resumes, jd):
    documents = resumes + [jd]
    vectors = vectorizer.fit_transform(documents)

    resume_vectors = vectors[:-1]
    jd_vector = vectors[-1]

    return resume_vectors, jd_vector
