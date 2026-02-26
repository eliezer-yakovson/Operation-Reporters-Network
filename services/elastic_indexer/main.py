from confluent_kafka import Consumer
from elasticsearch import Elasticsearch
import json
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("elastic-indexer")

consumer = Consumer({
    "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092"), 
    "group.id": os.getenv("KAFKA_GROUP_ID", "elastic-indexer-group"),
    "auto.offset.reset": "earliest",
})

es = Elasticsearch([os.getenv("ELASTICSEARCH_HOST", "http://elasticsearch:9200")])

consumer.subscribe(["RAW", "CLEAN", "ANALYTICS"])

try:
    while True:
        msg = consumer.poll(1.0)
        
        if msg is None:
            continue
        if msg.error():
            logger.error(f"Kafka error: {msg.error()}")
            continue
            
        try:
            data = json.loads(msg.value().decode("utf-8"))
            image_id = data.get("image_id")
            
            if not image_id:
                logger.warning("Message missing image_id, skipping.")
                continue

            es.update(
                index="images",
                id=image_id,
                doc=data,           
                doc_as_upsert=True   
            )
            
            logger.info(f"Successfully upserted data for image_id: {image_id}")
            
        except Exception as e:
            logger.error(f"Failed to process message or index to Elastic: {e}")

finally:
    logger.info("Closing consumer connection.")
    consumer.close()