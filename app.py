from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import openai
import os
import json

app = Flask(__name__)
CORS(app)

df = pd.read_csv('argo_profiles.csv')

openai.api_key = os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")

@app.route('/chat', methods=['POST'])
def chat():
    user_query = request.json.get('message', '')
    filters = extract_filters(user_query)
    filtered_data = apply_filters(filters)
    return jsonify({
        "question": user_query,
        "filters": filters,
        "results": filtered_data
    })

def extract_filters(query):
    prompt = f"""
    Extract filters for ARGO oceanographic data from this query.
    Return JSON with keys: parameter, lat_min, lat_max, lon_min, lon_max, time_start, time_end.
    Query: \"\"\"{query}\"\"\"
    JSON:
    """
    try:
        response = openai.Completion.create(
            engine="text-davinci-003",
            prompt=prompt,
            temperature=0,
            max_tokens=150
        )
        text = response.choices[0].text.strip()
        filters = json.loads(text)
        return filters
    except Exception as e:
        print("OpenAI API error:", e)
        return {}

def apply_filters(filters):
    filtered = df
    if not filters:
        return filtered.head(5).to_dict(orient='records')
    param = filters.get("parameter")
    if param:
        filtered = filtered[filtered['parameter'].str.contains(param, case=False, na=False)]
    lat_min, lat_max = filters.get("lat_min"), filters.get("lat_max")
    if lat_min is not None and lat_max is not None:
        filtered = filtered[(filtered['latitude'] >= lat_min) & (filtered['latitude'] <= lat_max)]
    lon_min, lon_max = filters.get("lon_min"), filters.get("lon_max")
    if lon_min is not None and lon_max is not None:
        filtered = filtered[(filtered['longitude'] >= lon_min) & (filtered['longitude'] <= lon_max)]
    time_start, time_end = filters.get("time_start"), filters.get("time_end")
    if time_start and time_end:
        filtered['time'] = pd.to_datetime(filtered['time'])
        filtered = filtered[(filtered['time'] >= time_start) & (filtered['time'] <= time_end)]
    return filtered.to_dict(orient='records')

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=5000, debug=True)
