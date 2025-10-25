import json
import re
import requests

def parse_granite_json(response_json):
    """
    Extracts and parses the JSON object inside the 'generated_text' field
    of Granite API response, which contains the JSON as a string.
    """
    text = response_json["results"][0]["generated_text"]
    # Regex to find JSON object {...} including multiline
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        json_str = match.group(0)
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            print("Error decoding JSON from Granite response")
            return None
    else:
        print("No JSON object found in Granite response text")
        return None

def extract_actions(token, project_id, transcript):
    url = "https://us-south.ml.cloud.ibm.com/ml/v1/text/generation?version=2023-05-29"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-Project-ID": project_id
    }

    prompt = f"""
Extract the key decisions, action items with assignee and deadline, and deadlines from the following meeting transcript.
Return the results as a JSON object with keys 'decisions', 'action_items', and 'deadlines'.

Transcript:
{transcript}

JSON:
"""

    payload = {
        "input": prompt,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens": 300,
            "min_new_tokens": 0,
            "stop_sequences": [],
            "repetition_penalty": 1.0
        },
        "model_id": "ibm/granite-3-3-8b-instruct",
        "project_id": project_id,
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 200:
        return parse_granite_json(response.json())
    else:
        print("❌ Extraction failed:", response.status_code, response.text)
        return None
