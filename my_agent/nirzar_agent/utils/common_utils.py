from uuid import uuid4

def generate_thread_id() -> str:
    return str(uuid4())