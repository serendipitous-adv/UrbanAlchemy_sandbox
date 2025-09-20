# tests/helpers.py

class MockUser:
    def __init__(self, name="Tester"):
        self.name = name
        self.id = 12345

class MockThread:
    def __init__(self, name="Test Thread"):
        self.name = name
        self.messages = []

    async def send(self, content):
        self.messages.append(content)
        print(f"[MockThread] Bot would send: {content}")

class MockCtx:
    def __init__(self):
        self.sent_messages = []

    async def send(self, content):
        self.sent_messages.append(content)
        print(f"[MockCtx] Bot would send: {content}")
