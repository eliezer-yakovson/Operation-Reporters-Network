from confluent_kafka import Consumer, Producer
import json
import os
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
consumer = Consumer({
    "bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:29092"),
    "group.id": os.getenv("KAFKA_GROUP_ID", "analytics-service-group"),
    "auto.offset.reset": "earliest",
})

producer = Producer({"bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:29092")})

consumer.subscribe(["CLEAN"])


def ten_most_common_words(text):
    words = text.split()
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    sorted_words = sorted(word_freq.items(), key=lambda item: item[1], reverse=True)
    return sorted_words[:10]

def extract_weapons(text):
    with open("weapons.txt", "r") as f:
        weapons = set(line.strip() for line in f)
    found_weapons = [weapon for weapon in weapons if weapon in text]
    return found_weapons  

def analyze_sentiment(text):
    nltk.download('vader_lexicon')
    sid = SentimentIntensityAnalyzer()
    sentiment_scores = sid.polarity_scores(text)
    compound_score = sentiment_scores['compound']
    if compound_score >= 0.5:
        return "positive"
    elif compound_score <= -0.5:
        return "negative"
    else:
        return "neutral"

try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None or msg.error():
            continue
        data = json.loads(msg.value().decode("utf-8"))
        cleaned_text = data.get("cleaned_text", "")
        top_words = ten_most_common_words(cleaned_text)
        weapons = extract_weapons(cleaned_text)
        sentiment = analyze_sentiment(cleaned_text)
        data["analytics"] = {"top_words": top_words, "weapons": weapons, "sentiment": sentiment}
        producer.produce("ANALYTICS", key=data["image_id"].encode("utf-8"), value=json.dumps(data).encode("utf-8"))
        producer.flush()
finally:
    consumer.close()
