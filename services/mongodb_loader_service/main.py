from fastapi import FastAPI, HTTPException, UploadFile
from pymongo import MongoClient
from gridfs import GridFS
import os
import logging

app = FastAPI(title="MongoDB Loader Service")

client = MongoClient(os.getenv("MONGODB_URI", "mongodb://localhost:27017"))
db = client[os.getenv("MONGODB_DB", "image_db")]
gfs = GridFS(db)

@app.post("/upload/")
async def upload_file(file: UploadFile):
    try:
        file_id = gfs.put(file.file, filename=file.filename)
        return {"message": "File uploaded successfully", "file_id": str(file_id)}
    except Exception as e:
        logging.error(f"Error uploading file to MongoDB: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
