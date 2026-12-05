"""Offline check of Nokia.get_attached_devices with sample JSON."""
import importlib.util
import sys
import types
from unittest import mock

pkg = types.ModuleType("cc")
pkg.__path__ = ["custom_components/nokiaxs2426gb"]
sys.modules["cc"] = pkg
for name in ("crypto_page", "const_nokia"):
    spec = importlib.util.spec_from_file_location(
        f"cc.{name}", f"custom_components/nokiaxs2426gb/{name}.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules[f"cc.{name}"] = mod
    try:
        spec.loader.exec_module(mod)
    except ImportError:
        mod.base64url_escape = mod.AESCipher = None
spec = importlib.util.spec_from_file_location("cc.nokia", "custom_components/nokiaxs2426gb/nokia.py")
nokia = importlib.util.module_from_spec(spec)
sys.modules["cc.nokia"] = nokia
spec.loader.exec_module(nokia)

data = {
    "device_cfg": [
        {"_oid": 738, "IPAddress": "192.168.1.42", "MACAddress": "6E:AD:F5:B1:A9:DD",
         "AddressSource": "Static", "Active": 1, "InterfaceType": "Ethernet",
         "LeaseTimeRemaining": 0, "SSIDInterface": "0",
         "X_ALU_COM_LastActiveTime": "05/12/2026 03:22:13 PM", "HostName": ""},
        {"MACAddress": "aa:bb:cc:dd:ee:01", "Active": 1, "HostName": "laptop", "IPAddress": ""},
        {"MACAddress": "aa:bb:cc:dd:ee:02", "Active": 1},
        {"MACAddress": "aa:bb:cc:dd:ee:03", "Active": 0},
    ],
    "alias_cfg": [
        {"_oid": 31, "HostName": "", "MACAddress": "6e:ad:f5:b1:a9:dd", "HostAlias": "OnePlus Saeed",
         "DeviceCategory": "PHONE", "ConfidenceLevel": 100, "Manufacturer": ""},
    ],
}
n = nokia.Nokia("x", "1.1.1.1", "u")
n.logged_in = lambda: True
resp = mock.Mock(ok=True, status_code=200)
resp.json.return_value = data
n._session.get = lambda *a, **k: resp
devs = n.get_attached_devices()
for d in devs:
    print(d)
assert [d.name for d in devs] == ["OnePlus Saeed", "laptop", "AA:BB:CC:DD:EE:02"]
a = devs[0].attributes
assert a["mac_address"] == "6E:AD:F5:B1:A9:DD" and a["ip_address"] == "192.168.1.42"
assert a["address_source"] == "Static" and a["device_category"] == "PHONE"
assert "manufacturer" not in a and devs[2].attributes["mac_address"]
assert nokia.Device("m", "n", "i").attributes is None
print("OK")
