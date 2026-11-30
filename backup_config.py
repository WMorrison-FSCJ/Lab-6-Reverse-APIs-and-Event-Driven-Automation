import os
from datetime import datetime
from netmiko import ConnectHandler

DEVICE = dict(device_type="cisco_ios", host=os.getenv("DEV_HOST"),
              username=os.getenv("DEV_USER"), password=os.getenv("DEV_PASS"), port=22)

with ConnectHandler(**DEVICE) as conn:
    out = conn.send_command("show running-config")

open("data/device_running_config.txt", "w").write(out)
with open("logs/lab6.log", "a") as f:
    f.write(f"{datetime.now().isoformat()} CONFIG_BACKUP_SAVED\n")
print("saved", len(out), "bytes")
