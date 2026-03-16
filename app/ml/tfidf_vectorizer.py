from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import scipy.sparse


class GenreTfidfVectorizer:
    """
    Wraps scikit-learn TF-IDF for genre document vectorisation.
    Documents are whitespace-separated genre tag strings.
    """

    def __init__(self) -> None:
        self._vectorizer = TfidfVectorizer(token_pattern=r"[^\s]+")
        self._fitted = False

    def fit_transform(self, documents: list[str]) -> scipy.sparse.csr_matrix:
        matrix = self._vectorizer.fit_transform(documents)
        self._fitted = True
        return matrix

    def transform(self, documents: list[str]) -> scipy.sparse.csr_matrix:
        if not self._fitted:
            raise RuntimeError("Vectorizer must be fit before calling transform.")
        return self._vectorizer.transform(documents)

    @property
    def vocabulary(self) -> dict[str, int]:
        return self._vectorizer.vocabulary_

    @staticmethod
    def cosine_similarities(
        user_vec: scipy.sparse.csr_matrix,
        candidate_vecs: scipy.sparse.csr_matrix,
    ) -> np.ndarray:
        return cosine_similarity(user_vec, candidate_vecs).flatten()
