import json
import os

class Database:
    def __init__(self):
        self.file = "data.json"
        self.data = self.load()
    
    def load(self):
        if os.path.exists(self.file):
            with open(self.file, 'r') as f:
                return json.load(f)
        return {"admin_authenticated": {}, "promoted_channels": [self.get_default_channel()]}
    
    def save(self):
        with open(self.file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def get_default_channel(self):
        from config import DEFAULT_CHANNEL, DEFAULT_CHANNEL_URL
        return {"name": DEFAULT_CHANNEL, "url": DEFAULT_CHANNEL_URL}
    
    def is_admin_authenticated(self, user_id):
        return str(user_id) in self.data.get("admin_authenticated", {})
    
    def authenticate_admin(self, user_id):
        if "admin_authenticated" not in self.data:
            self.data["admin_authenticated"] = {}
        self.data["admin_authenticated"][str(user_id)] = True
        self.save()
    
    def add_promoted_channel(self, name, url):
        self.data["promoted_channels"].append({"name": name, "url": url})
        self.save()
    
    def get_promoted_channels(self):
        return self.data.get("promoted_channels", [self.get_default_channel()])
    
    def delete_promoted_channel(self, index):
        if 0 < index <= len(self.data["promoted_channels"]):
            self.data["promoted_channels"].pop(index - 1)
            self.save()
            return True
        return False

db = Database()
