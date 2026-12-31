"""MongoDB CRUD operations, adapted from the original AnimalShelter module."""

import os


class AnimalShelter:
    def __init__(self, uri=None, db="animal_shelter", collection="outcomes", *, client=None):
        if client is None:
            from pymongo import MongoClient
            uri = uri or os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
            client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.client = client
        self.database = client[db]
        self.collection = self.database[collection]

    def create(self, data):
        if not isinstance(data, dict) or not data:
            raise ValueError("A non-empty document is required")
        # Copy so PyMongo does not add an _id to the caller's original dict.
        return self.collection.insert_one(dict(data)).acknowledged

    def read(self, search):
        if not isinstance(search, dict):
            raise ValueError("Search must be a dictionary")
        return list(self.collection.find(search))

    def update(self, query, update_values):
        if not isinstance(query, dict) or not query:
            raise ValueError("A non-empty update query is required")
        if not isinstance(update_values, dict) or not update_values:
            raise ValueError("Non-empty update values are required")
        result = self.collection.update_one(query, {"$set": update_values})
        return result.matched_count == 1

    def delete(self, query):
        if not isinstance(query, dict) or not query:
            raise ValueError("A non-empty delete query is required")
        return self.collection.delete_one(query).deleted_count == 1

    def close(self):
        self.client.close()
