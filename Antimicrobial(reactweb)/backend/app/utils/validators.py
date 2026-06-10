def validate_bacteria_input(data: dict):
    if not isinstance(data, dict):
        raise ValueError("Invalid input format")

    if "Genome ID" in data:
        if not isinstance(data["Genome ID"], str):
            raise ValueError("Genome ID must be string")

    if "Collection Year" in data:
        year = int(data["Collection Year"])
        if year < 1900 or year > 2100:
            raise ValueError("Invalid collection year")

    return True


def validate_antibiotic_name(name: str):
    if not name:
        raise ValueError("Antibiotic name required")
    return name.lower().strip()
