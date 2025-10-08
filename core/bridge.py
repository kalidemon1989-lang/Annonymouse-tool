import json
import os

BRIDGE_FILE = "/root/.kalidemon/tmp/bridge.json"

def set_data(module, data):
    bridge = {}
    if os.path.exists(BRIDGE_FILE):
        with open(BRIDGE_FILE, "r") as f:
            bridge = json.load(f)
    bridge[module] = data
    with open(BRIDGE_FILE, "w") as f:
        json.dump(bridge, f, indent=2)

def get_data(module):
    if not os.path.exists(BRIDGE_FILE):
        return None
    with open(BRIDGE_FILE, "r") as f:
        bridge = json.load(f)
    return bridge.get(module)

def reset_bridge():
    open(BRIDGE_FILE, "w").write("{}")
