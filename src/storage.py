import json
import os


class Storage:
    def citeste_json(self, cale, implicit):
        if not os.path.exists(cale):
            return implicit
        with open(cale, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return implicit

    def scrie_json(self, cale, data):
        os.makedirs(os.path.dirname(cale), exist_ok=True)
        with open(cale, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
