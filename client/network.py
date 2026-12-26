import json
import os
import queue
import threading
from websockets.sync.client import connect
from shared.constants import MESSAGE_TYPE

class Network:
    def __init__(self, url):
        self.ws = connect(url)
        self.inbox = queue.Queue()
        self.thread = threading.Thread(target=self.message_collector)
        self.thread.start()

    def message_collector(self):
        try:
            for msg in self.ws:
                self.inbox.put(json.loads(msg))
        except Exception:
            self.inbox.put({"type": MESSAGE_TYPE.ERROR, "msg": "Connection problems"})

    def send(self, msg_type, **fields):
        self.ws.send(json.dumps({"type": msg_type, **fields}))

    def poll(self):
        messages = []
        while not self.inbox.empty():
            messages.append(self.inbox.get())
        return messages



