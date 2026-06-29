class ExternalAPIException(Exception):
    """Échec d'appel vers une API externe (Open-Meteo, Overpass, GloFAS...)"""
    def __init__(self, api_name: str, detail: str):
        self.api_name = api_name
        self.detail   = detail
        super().__init__(f"[{api_name}] {detail}")

class LLMException(Exception):
    """Échec de l'appel Groq ou parsing JSON invalide"""
    pass

class InvalidPayloadException(Exception):
    """Payload reçu de Laravel invalide ou incomplet"""
    pass