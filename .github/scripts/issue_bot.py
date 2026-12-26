import json
import os
import urllib.error
import urllib.request

token = os.environ["GITHUB_TOKEN"]
event_path = os.environ["EVENT_PATH"]

with open(event_path, "r", encoding="utf-8") as f:
    event = json.load(f)

issue = event["issue"]
issue_number = issue["number"]
author = issue["user"]["login"]
repo_full_name = event["repository"]["full_name"]

base_url = f"https://api.github.com/repos/{repo_full_name}/issues/{issue_number}"
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "Content-Type": "application/json",
}

def gh_request(method: str, url: str, payload: dict):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req) as resp:
        return resp.status

# 1. Izoh qoldirish
comment_body = f"Salom @{author}! Murojaatingiz uchun rahmat. Tez orada ko‘rib chiqamiz."
gh_request("POST", f"{base_url}/comments", {"body": comment_body})

# 2. Label qo'shish
try:
    gh_request("POST", f"{base_url}/labels", {"labels": ["needs-triage"]})
except urllib.error.HTTPError as e:
    if e.code not in (404, 422):
        raise
      
