import json
import urllib.request


class Notifier:
    def __init__(self, topic: str, server: str = "https://ntfy.sh"):
        self._url = f"{server.rstrip('/')}/{topic}"

    def send(self, title: str, message: str, priority: int = 3):
        """priority: 1=min 2=low 3=default 4=high 5=urgent/max"""
        data = json.dumps({"title": title, "message": message, "priority": priority}).encode()
        req = urllib.request.Request(
            self._url, data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=10)
        print(f"  Notification sent: [{priority}] {title}")
