from fastapi import FastAPI, HTTPException
from elasticsearch import Elasticsearch
import os
import logging

app = FastAPI(title="Query API Service")

es = Elasticsearch([os.getenv("ELASTICSEARCH_HOST", "http://localhost:9200")])

@app.get("/search/")
async def search_images(query: str):
    try:
        response = es.search(index="images", body={
            "query": {
                "multi_match": {
                    "query": query,
                    "fields": ["raw_text", "cleaned_text"]
                }
            }
        })
        return response["hits"]["hits"]
    except Exception as e:
        logging.error(f"Error searching images: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
