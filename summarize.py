import requests

def summarize_transcript(transcript, token, project_id):
    url = "https://us-south.ml.cloud.ibm.com/ml/v1/text/generation?version=2023-05-29"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    prompt = f"""
Summarize the following meeting transcript into concise, clear bullet points. 
Focus on important topics, decisions, and discussions.

Transcript:
{transcript}

Summary:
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
        "moderations": {
            "hap": {
                "input": {
                    "enabled": True,
                    "threshold": 0.5,
                    "mask": {"remove_entity_value": True}
                },
                "output": {
                    "enabled": True,
                    "threshold": 0.5,
                    "mask": {"remove_entity_value": True}
                }
            },
            "pii": {
                "input": {
                    "enabled": True,
                    "threshold": 0.5,
                    "mask": {"remove_entity_value": True}
                },
                "output": {
                    "enabled": True,
                    "threshold": 0.5,
                    "mask": {"remove_entity_value": True}
                }
            },
            "granite_guardian": {
                "input": {
                    "enabled": False,
                    "threshold": 1
                }
            }
        }
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 200:
        data = response.json()
        # Depending on response format, try to extract summary text
        if "results" in data and len(data["results"]) > 0:
            return data["results"][0].get("generated_text", "").strip()
        else:
            return data.get("generated_text", "").strip()
    else:
        print("❌ Summarization failed:", response.status_code, response.text)
        return None
