"""
Simple Jac API Client with Authentication
"""
import requests
import json

class JacClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None
        self.session = requests.Session()
    
    def create_user_and_login(self, username="admin", password="admin123"):
        """Create user and login to get auth token"""
        try:
            # Try to create user (will fail if exists, that's ok)
            create_response = self.session.post(
                f"{self.base_url}/user/create",
                json={"username": username, "password": password}
            )
            
            # Login to get token
            login_response = self.session.post(
                f"{self.base_url}/user/login",
                json={"username": username, "password": password}
            )
            
            if login_response.status_code == 200:
                data = login_response.json()
                self.token = data.get("token")
                # Set auth header for future requests
                self.session.headers.update({"Authorization": f"Bearer {self.token}"})
                return True
            return False
        except Exception as e:
            print(f"Auth error: {e}")
            return False
    
    def call_walker(self, walker_name, data=None):
        """Call a walker endpoint"""
        if not self.token:
            if not self.create_user_and_login():
                return {"status": "error", "message": "Authentication failed"}
        
        try:
            response = self.session.post(
                f"{self.base_url}/walker/{walker_name}",
                json=data or {}
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                # Token expired, try to re-login
                if self.create_user_and_login():
                    response = self.session.post(
                        f"{self.base_url}/walker/{walker_name}",
                        json=data or {}
                    )
                    if response.status_code == 200:
                        return response.json()
            
            return {
                "status": "error",
                "message": f"API Error: {response.status_code}",
                "details": response.text
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def health_check(self):
        """Check if Jac API is healthy"""
        try:
            result = self.call_walker("HealthCheck")
            return result.get("status") == "healthy"
        except:
            return False
    
    def generate_documentation(self, github_url):
        """Generate documentation via Jac API"""
        return self.call_walker("GenerateDocumentation", {"github_url": github_url})
    
    def list_documentation(self):
        """List all generated documentation"""
        return self.call_walker("ListDocumentation")
    
    def download_documentation(self, repository_name):
        """Download specific documentation"""
        return self.call_walker("DownloadDocumentation", {"repository_name": repository_name})
