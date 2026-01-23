from .base import BaseWriter

class JSONWriter(BaseWriter):
    # example implementation of a JSON writer we can write any provider/lookerstudio or others..
    def write(self, data):
        import json
        return json.dumps(data, indent=4)