from pymongo import MongoClient
from config import Config
MONGO_URI = "mongodb://localhost:27017"

client = MongoClient(MONGO_URI)

db = client["quantum_resistant_encryption"]

users_collection = db["users"]
files_collection = db["files"]
logs_collection = db["logs"]

