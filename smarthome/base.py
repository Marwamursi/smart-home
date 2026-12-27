"""Base class + registry. Every appliance is a plugin: add a class, decorate it, done."""
REGISTRY = {}


def register(cls):
    """Class decorator: makes the appliance appear in the system automatically."""
    REGISTRY[cls.id] = cls()
    return cls


class Appliance:
    id = ""
    name = ""
    # type_id -> human label. The user picks one of these in the UI.
    types = {}
    # extra inputs the UI should show: [{"name","label","options":[[value,label],..]}]
    fields = []

    def describe(self):
        return {"id": self.id, "name": self.name,
                "types": [{"id": k, "label": v} for k, v in self.types.items()],
                "fields": self.fields}

    def analyze(self, device_type, data, image=None):
        """Return a recommendation dict. Implemented per appliance in later steps."""
        return {"status": "not_implemented",
                "message": f"{self.name} ({self.types.get(device_type, device_type)}) is registered "
                           "but its logic is not built yet."}


def get(appliance_id):
    return REGISTRY.get(appliance_id)


def all_described():
    return [a.describe() for a in REGISTRY.values()]
