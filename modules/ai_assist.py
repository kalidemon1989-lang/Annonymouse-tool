class Assistant:
    def __init__(self):
        pass

    def get_hint(self, topic):
        hints = {
            "camera": "Sprawdź dostępność kamery przez scrcpy lub ADB.",
            "wifi": "Użyj modułu wifi_buster do testów penetracyjnych.",
            "phone": "Zeskanuj urządzenie za pomocą phone_scanner."
        }
        return hints.get(topic, "Brak podpowiedzi dla tego tematu.")
