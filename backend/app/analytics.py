from typing import List, Dict
import re
from collections import Counter

TOKEN = re.compile(r"[A-Za-z]{4,}")

def get_top_terms(articles, limit: int = 12) -> List[Dict[str,int]]:
    docs = articles.list_articles(skip=0, limit=200)
    bag = Counter()
    for d in docs:
        text = (d.get("title","") + " " + d.get("text","")).lower()
        for tok in TOKEN.findall(text):
            if tok in {"about","this","that","with","from","their","there","which","because"}:
                continue
            bag[tok]+=1
    top = bag.most_common(limit)
    return [{"term":k,"count":v} for k,v in top]
