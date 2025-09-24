import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.title("FloatChat - ARGO Ocean Data AI Chatbot")

user_input = st.text_input("Ask about ARGO floats:")

if st.button("Send") and user_input.strip():
    res = requests.post("http://localhost:5000/chat", json={"message": user_input})
    if res.status_code == 200:
        data = res.json()
        st.write("### Your Question:")
        st.write(data.get("question", ""))
        
        st.write("### Applied Filters:")
        st.json(data.get("filters", {}))
        
        results = data.get("results", [])
        if results:
            df = pd.DataFrame(results)
            st.dataframe(df)

            # Map plot of float locations using Plotly and OpenStreetMap
            fig = px.scatter_mapbox(df, lat="latitude", lon="longitude", color="parameter",
                                    zoom=1, height=300, mapbox_style="open-street-map")
            st.plotly_chart(fig)
        else:
            st.write("No data found for your query.")
    else:
        st.error("Failed to connect to backend API.")


