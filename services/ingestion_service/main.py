from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel
from typing import Dict
import os
import pytesseract
from PIL import Image
from io import BytesIO
from confluent_kafka import Producer
import json
import logging
import requests
import mimetypes


app = FastAPI(title="Ingestion Service")

producer = Producer({"bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:29092")})

class ImageMetadata(BaseModel):
    image_id: str
    raw_text: str
    metadata: Dict[str, str]

@app.post("/scan-directory/")
async def scan_directory():
    directory = os.getenv("IMAGE_DIRECTORY", "./images")
    
    if not os.path.exists(directory):
        raise HTTPException(status_code=404, detail=f"Directory {directory} not found")

    results = []
    
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        
        if not os.path.isfile(filepath):
            continue

        try:
            with open(filepath, "rb") as f:
                file_bytes = f.read()
                
            file_size = len(file_bytes)
            image_id = os.path.splitext(filename)[0]
            
            image = Image.open(BytesIO(file_bytes))
            raw_text = pytesseract.image_to_string(image)
            
            metadata = {
                "file_size_bytes": str(file_size),
                "width": str(image.width),
                "height": str(image.height),
                "file_format": str(image.format)
            }
            
            image_metadata = ImageMetadata(image_id=image_id, raw_text=raw_text, metadata=metadata)
            produce("RAW", image_id, image_metadata.model_dump())
            
            content_type, _ = mimetypes.guess_type(filepath)
            content_type = content_type or "application/octet-stream"
            
            mongodb_url = os.getenv("MONGODB_LOADER_URL", "http://mongodb_loader_service:8001/upload/")
            files = {"file": (filename, file_bytes, content_type)}
            response = requests.post(mongodb_url, files=files)
            
            if response.status_code != 200:
                results.append({"image_id": image_id, "status": "failed_mongo"})
            else:
                results.append({"image_id": image_id, "status": "success"})

        except Exception as e:
            logging.error(f"Error processing {filename}: {e}")
            results.append({"image_id": filename, "status": f"error: {str(e)}"})

    return {"message": "Directory scan completed", "results": results}

def produce(topic: str, key: str, value: dict):
    producer.produce(
        topic,
        key=key.encode("utf-8"),
        value=json.dumps(value).encode("utf-8"),
    )
    producer.flush()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
