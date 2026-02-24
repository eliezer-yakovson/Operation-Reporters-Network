from confluent_kafka import Consumer, Producer
import json
import os
import re
import logging

consumer = Consumer({
    "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:29092"),
    "group.id": os.getenv("KAFKA_GROUP_ID", "clean-service-group"),
    "auto.offset.reset": "earliest",
})

producer = Producer({"bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:29092")})

consumer.subscribe(["RAW"])

stop_words = set(["and", "or", "but", "if", "while", "with", "the", "a", "an"])

try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None or msg.error():
            continue
        data = json.loads(msg.value().decode("utf-8"))
        raw_text = data.get("raw_text", "")
        cleaned_text = re.sub(r'[\W_]+', ' ', raw_text).lower()
        cleaned_text = ' '.join([word for word in cleaned_text.split() if word not in stop_words])
        data["cleaned_text"] = cleaned_text
        producer.produce("CLEAN", key=data["image_id"].encode("utf-8"), value=json.dumps(data).encode("utf-8"))
        producer.flush()
finally:
    consumer.close()
