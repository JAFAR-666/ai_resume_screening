from sklearn.metrics.pairwise import cosine_similarity

def match(resume_vectors, jd_vector):
    similarity_scores = cosine_similarity(resume_vectors, jd_vector)
    return similarity_scores.flatten()
