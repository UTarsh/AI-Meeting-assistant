import requests
import base64

def create_jira_task(task, assignee_email, deadline, jira_base_url, jira_project_key, jira_email, jira_api_token):
    auth_str = f"{jira_email}:{jira_api_token}"
    auth_b64 = base64.b64encode(auth_str.encode()).decode()

    url = f"{jira_base_url}/rest/api/3/issue"
    headers = {
        "Authorization": f"Basic {auth_b64}",
        "Content-Type": "application/json"
    }

    data = {
        "fields": {
            "project": {"key": jira_project_key},
            "summary": task,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Automatically created from AI Meeting Assistant. Deadline: {deadline}"
                            }
                        ]
                    }
                ]
            },
            "issuetype": {"id": "10034"},  # Use the "Idea" issue type ID
        }
    }

    if assignee_email:
        data["fields"]["assignee"] = {"emailAddress": assignee_email}

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 201:
        issue_key = response.json().get("key")
        print(f"✅ Jira task created: {issue_key}")
        return issue_key
    else:
        print(f"❌ Failed to create Jira task: {response.status_code} {response.text}")
        return None
