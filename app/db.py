from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

# print(os.getenv("MONGODB_URL"))

def get_db_client():
    try:
        # Fixed typo in env var name if it was indeed MONGODB_URL in .env
        client = MongoClient(os.getenv("MONGODB_URL")) 
        print("connected to mongodb ")
        return client
    except Exception as e:
        print("not connected to mongodb")
        return {"message": str(e), "status": "error","data": None}

client = get_db_client()
db = client['database_scrap'] # Todo is the name of the database
print(db)