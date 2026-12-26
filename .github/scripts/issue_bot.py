import json
import os
import urllib.error
import urllib.parse
import urllib.request

token = os.environ["GITHUB_TOKEN"]
event_path = os.environ["EVENT_PATH"]
tg_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
tg_chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

with open(event_path, "r", encoding="utf-8") as f:
    event = json.load(f)

issue = event["issue"]
issue_number = issue["number"]
issue_title = issue.get("title", "")
issue_url = issue.get("html_url", "")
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

# 1. GitHub'da salomlashuv izohi
comment_body = (
    f"Salom @{author}! Murojaatingiz uchun rahmat. "
    f"Tez orada ko‘rib chiqamiz."
)
gh_request("POST", f"{base_url}/comments", {"body": comment_body})

# 2. Label qo'shish
try:
    gh_request("POST", f"{base_url}/labels", {"labels": ["needs-triage"]})
except urllib.error.HTTPError as e:
    if e.code not in (404, 422):
        raise

# 3. Telegram botga xabar yuborish
if tg_token and tg_chat_id:
    tg_text = (
        f"🆕 Yangi Issue #{issue_number}\n"
        f"Repozitoriya: {repo_full_name}\n"
        f"Muallif: @{author}\n"
        f"Sarlavha: {issue_title}\n"
        f"Havola: {issue_url}"
    )
    tg_url = f"https://api.telegram.org/bot{tg_token}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": tg_chat_id,
        "text": tg_text,
    }).encode("utf-8")
    req = urllib.request.Request(tg_url, data=payload, method="POST")
    with urllib.request.urlopen(req) as resp:
        resp.read()
        
      
