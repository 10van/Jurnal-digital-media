import os
import hashlib
from dataclasses import asdict
from storage import Storage


class Api:
    def __init__(self):
        self.storage = Storage()
        self.folder_date = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
        self.folder_recenzii = os.path.join(self.folder_date, "recenzii")
        self.cale_useri = os.path.join(self.folder_date, "useri.json")

    def cripteaza(self, parola):
        return hashlib.sha256(parola.encode("utf-8")).hexdigest()

    def register(self, username, parola):
        useri = self.storage.citeste_json(self.cale_useri, {})
        if username in useri:
            return False
        useri[username] = self.cripteaza(parola)
        self.storage.scrie_json(self.cale_useri, useri)
        return True

    def login(self, username, parola):
        useri = self.storage.citeste_json(self.cale_useri, {})
        return useri.get(username) == self.cripteaza(parola)

    def cale_recenzii(self, username):
        return os.path.join(self.folder_recenzii, f"{username}.json")

    def incarca_recenzii(self, username):
        return self.storage.citeste_json(self.cale_recenzii(username), [])

    def salveaza_recenzie(self, username, recenzie):
        data = self.incarca_recenzii(username)
        data.append(asdict(recenzie))
        self.storage.scrie_json(self.cale_recenzii(username), data)
