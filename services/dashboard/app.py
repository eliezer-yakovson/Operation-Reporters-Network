import streamlit as st
import requests
import os

API_URL = os.getenv("QUERY_API_URL", "http://localhost:8002")

st.title("Image Search Dashboard")

query = st.text_input("Enter search query:")

if st.button("Search"):
    response = requests.get(f"{API_URL}/search/", params={"query": query})
    if response.status_code == 200:
        results = response.json()
        for result in results:
            st.write(result["_source"])
    else:
        st.error("Error fetching search results")
