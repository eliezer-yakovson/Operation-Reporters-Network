from confluent_kafka import Consumer
from elasticsearch import Elasticsearch
import json
import os
import logging

consumer = Consumer({
    "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:29092"),
    "group.id": os.getenv("KAFKA_GROUP_ID", "elastic-indexer-group"),
    "auto.offset.reset": "earliest",
})

es = Elasticsearch([os.getenv("ELASTICSEARCH_HOST", "http://localhost:9200")])

consumer.subscribe(["RAW", "CLEAN", "ANALYTICS"])

data_store = {}

try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None or msg.error():
            continue
        data = json.loads(msg.value().decode("utf-8"))
        image_id = data["image_id"]
        if image_id not in data_store:
            data_store[image_id] = {}
        data_store[image_id].update(data)
        es.index(index="images", id=image_id, body=data_store[image_id])
finally:
    consumer.close()
