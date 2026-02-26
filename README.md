# מבצע רשת הכתבים

This project implements a modular and distributed event-driven pipeline for processing images, extracting text, and indexing for search.

## Services

- **Ingestion Service**: Handles image upload, metadata extraction, and text extraction using OCR.
- **MongoDB Loader Service**: Stores binary files in MongoDB using GridFS.
- **Clean Service**: Cleans and processes raw text data.
- **Analytics Service**: Computes basic analytics on text data.
- **Elastic Indexer**: Indexes data into Elasticsearch for search.
- **Query API**: Provides a REST API for searching indexed data.
- **Dashboard**: A Streamlit-based UI for interactive data exploration.

## Technologies

- Python 3.10+
- FastAPI
- Apache Kafka
- MongoDB + GridFS
- Elasticsearch
- Streamlit
- pytesseract for OCR

## Setup Instructions

1. **Docker**: Ensure Docker and Docker Compose are installed.

2. **Environment Variables**: Configure environment variables in `k8s/configmap.yaml` and `k8s/secret.yaml`.

3. **Build and Run**:
   ```bash
   docker-compose up --build
   ```

4. **Access Services**:
   - Ingestion Service: `http://localhost:8000`
   - MongoDB Loader Service: `http://localhost:8001`
   - Query API: `http://localhost:8002`
   - Dashboard: `http://localhost:8501`

5. **Kubernetes Deployment**:
   - Apply Kubernetes manifests:
     ```bash
     kubectl apply -f k8s/
     ```

## Notes

- Ensure Kafka and Elasticsearch are properly configured and running.
- Use the Kafka UI at `http://localhost:8080` to monitor Kafka topics.
