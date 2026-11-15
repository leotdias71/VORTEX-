import os
import urllib.request
import json

class AgenteACAccessControl:
    def __init__(self):
        self.github_token = os.environ.get("GITHUB_TOKEN", "")
        self.repo_owner = "leotdias71"
        self.repo_name = "VORTEX-"

    def audit_credentials(self) -> dict:
        status = {
            "token_present": bool(self.github_token),
            "api_reachable": False,
            "authenticated_user": None
        }
        if not self.github_token:
            return status

        req = urllib.request.Request(
            "https://api.github.com/user",
            headers={"Authorization": f"token {self.github_token}"}
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode('utf-8'))
                    status["api_reachable"] = True
                    status["authenticated_user"] = data.get("login")
        except Exception:
            pass
        return status

if __name__ == "__main__":
    ac = AgenteACAccessControl()
    audit = ac.audit_credentials()
    print(f"Status Token: {audit['token_present']} | Usuario API: {audit['authenticated_user']}")
