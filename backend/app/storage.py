import os
from typing import Any, Dict, List, Optional
from datetime import datetime
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME","sma")

class Articles:
    def __init__(self):
        self.client = MongoClient(MONGO_URI) if MONGO_URI else None
        self.db = self.client[DB_NAME] if self.client else None
        self.col = self.db["articles"] if self.db else None

    def add_article(self, title: str, text: str, source: Optional[str] = None):
        if not self.col:
            return None
        doc = {"title": title, "text": text, "source": source, "created_at": datetime.utcnow()}
        res = self.col.insert_one(doc)
        return res.inserted_id

    def add_prediction(self, title: str, text: str, result: Dict[str,Any]):
        if not self.col:
            return None
        doc = {"title": title, "text": text, "pred": result, "created_at": datetime.utcnow()}
        self.col.insert_one(doc)
        return True

    def list_articles(self, skip: int = 0, limit: int = 20):
        if not self.col:
            return []
        cursor = self.col.find({}).sort("created_at",-1).skip(skip).limit(limit)
        out = []
        for d in cursor:
            d["_id"] = str(d["_id"])
            d["text"] = (d.get("text","")[:220] + "...") if len(d.get("text",""))>220 else d.get("text","")
            out.append(d)
        return out
