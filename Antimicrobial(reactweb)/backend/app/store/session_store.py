import uuid

TEST_SESSIONS = {}

def create_session(features: dict, source: str):
    test_id = str(uuid.uuid4())

    TEST_SESSIONS[test_id] = {
        "source": source,
        "features": features
    }

    return test_id

def get_session(test_id: str):
    return TEST_SESSIONS.get(test_id)
