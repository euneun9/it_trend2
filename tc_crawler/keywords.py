from typing import List, Tuple
import re
from sklearn.feature_extraction.text import TfidfVectorizer

# Minimal stopword lists (extendable)
_EN_STOP = {
	"the","and","for","with","that","this","from","have","has","are","was","were","will","would","could","should","into","over","under","between","more","most","less","least","about","than","its","it","they","them","their","on","in","at","to","of","a","an","as","by","is","be","or","not","but","so","we","you","our","us"
}
_KO_STOP = {
	"그리고","그러나","하지만","또한","또는","등","에서","으로","에게","에서","까지","보다","및","등등","이는","그","이","저","것","수","때문","대한","대한","에서의","이다","있다","했다","한다","중","등의","중의","같은","등에","또","및","만","것은","하는","했다"
}


def tokenize(text: str) -> List[str]:
	# Split on non-Korean/English/number, keep length >= 2
	tokens = re.split(r"[^0-9A-Za-z\u3131-\u318E\uAC00-\uD7A3]+", text)
	result: List[str] = []
	for t in tokens:
		if len(t) < 2:
			continue
		lt = t.lower()
		if lt.isnumeric():
			continue
		if lt in _EN_STOP or t in _KO_STOP:
			continue
		result.append(lt)
	return result


def extract_keywords(texts: List[str], top_n: int = 15) -> Tuple[List[str], List[float]]:
	if not texts:
		return [], []
	n_docs = len(texts)
	max_df = 1.0 if n_docs == 1 else 0.9
	vectorizer = TfidfVectorizer(
		tokenizer=tokenize,
		token_pattern=None,
		lowercase=False,
		max_df=max_df,
		min_df=1,
		ngram_range=(1, 2),
		max_features=3000,
	)
	try:
		X = vectorizer.fit_transform(texts)
	except ValueError:
		return [], []
	if X.shape[1] == 0:
		return [], []
	avg_scores = X.mean(axis=0).A1
	terms = vectorizer.get_feature_names_out()
	pairs = list(zip(terms, avg_scores))
	pairs.sort(key=lambda x: x[1], reverse=True)
	top_terms = [w for w, _ in pairs[:top_n]]
	top_scores = [s for _, s in pairs[:top_n]]
	return top_terms, top_scores
