import re

STOPWORDS = {"the", "is", "a", "and"}
text = "The quick brown fox is quick and fast!"

keywords = set(re.findall(r"[a-z]+", text.lower())) - STOPWORDS
# Result: {'quick', 'brown', 'fox', 'fast'}
print(keywords)
