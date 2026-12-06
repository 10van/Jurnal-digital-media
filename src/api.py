import os
import json
import shutil
import hashlib
import urllib.request
from datetime import datetime
from dataclasses import asdict
from storage import Storage


class TimpApi:
    URL = "https://timeapi.io/api/time/current/zone?timeZone=Europe/Bucharest"

    def data_curenta(self):
        try:
            with urllib.request.urlopen(self.URL, timeout=5) as raspuns:
                d = json.loads(raspuns.read().decode("utf-8"))
            return f"{d['year']}-{d['month']:02d}-{d['day']:02d} {d['hour']:02d}:{d['minute']:02d}"
        except Exception:
            return datetime.now().strftime("%Y-%m-%d %H:%M")


class Api:
    def __init__(self):
        self.storage = Storage()
        self.timp = TimpApi()
        self.folder_date = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
        self.folder_recenzii = os.path.join(self.folder_date, "recenzii")
        self.folder_imagini = os.path.join(self.folder_date, "imagini")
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

    def cale_imagine(self, cale_relativa):
        if not cale_relativa:
            return ""
        return os.path.join(self.folder_date, *cale_relativa.split("/"))

    def copiaza_imagine(self, username, cale_sursa):
        folder = os.path.join(self.folder_imagini, username)
        os.makedirs(folder, exist_ok=True)
        extensie = os.path.splitext(cale_sursa)[1].lower()
        nume = datetime.now().strftime("%Y%m%d%H%M%S%f") + extensie
        shutil.copy(cale_sursa, os.path.join(folder, nume))
        return f"imagini/{username}/{nume}"

    def incarca_recenzii(self, username):
        return self.storage.citeste_json(self.cale_recenzii(username), [])

    def salveaza_recenzie(self, username, recenzie, cale_imagine_sursa=""):
        recenzie.data_salvare = self.timp.data_curenta()
        if cale_imagine_sursa:
            recenzie.cale_imagine = self.copiaza_imagine(username, cale_imagine_sursa)
        data = self.incarca_recenzii(username)
        data.append(asdict(recenzie))
        self.storage.scrie_json(self.cale_recenzii(username), data)

    def sterge_recenzie(self, username, recenzie):
        data = self.incarca_recenzii(username)
        if recenzie in data:
            data.remove(recenzie)
            self.storage.scrie_json(self.cale_recenzii(username), data)
            cale = self.cale_imagine(recenzie.get("cale_imagine", ""))
            if cale and os.path.exists(cale):
                os.remove(cale)
