import streamlit as st
import requests
import os
import logging
import pandas as pd


API_URL = os.getenv("QUERY_API_URL", "http://localhost:8002")

st.title("Image Search Dashboard")

query = st.text_input("Enter search query:")
if st.button("Search"):
    response = requests.get(f"{API_URL}/search/", params={"query": query})
    if response.status_code == 200:
        results = response.json()
        for result in results:
            logging.basicConfig(level=logging.INFO)
            logging.info(f"Search result: {result}")
            st.write(result["_source"])
            st.scatter_chart(
                pd.DataFrame([result["_source"]["metadata"]]),
                x="width",
                y="height",
                size="file_size_bytes",
                color="#FF4B4B"
            )
    else:
        logging.error(f"Error fetching search results: {response.status_code}")
        st.error("Error fetching search results")
        
        

