class PumpService:
    def __init__(self, storage_service):
        self.storage_service = storage_service

    def set_state(self, state, source="manual"):
        normalized_state = state.upper()
        self.storage_service.set_pump_state(normalized_state, source=source)
        return normalized_state

    def get_state(self):
        return self.storage_service.get_pump_state()
