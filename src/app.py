import os, json, requests
from datetime import datetime
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

os.makedirs("data", exist_ok=True); os.makedirs("logs", exist_ok=True)
TOKEN = os.getenv("WEBHOOK_TOKEN", "change-me")

def log(marker, **fields):
    extra = " ".join(f"{k}={v}" for k, v in fields.items())
    with open("logs/lab6.log", "a") as f:
        f.write(f"{datetime.now().isoformat()} {marker} {extra}\n")

app = FastAPI()

@app.on_event("startup")
def startup():
    log("SERVER_STARTED")

def check_token(x_webhook_token: str | None):
    if x_webhook_token != TOKEN:
        log("SECURITY_VALIDATION=FAIL")
        raise HTTPException(status_code=401, detail="Unauthorized")
    log("SECURITY_VALIDATION=PASS")

@app.post("/joke")
def joke(x_webhook_token: str | None = Header(default=None)):
    check_token(x_webhook_token)
    log("WEBHOOK_RECEIVED=/joke")
    r = requests.get("https://icanhazdadjoke.com/", headers={"Accept": "application/json"}, timeout=10)
    log("JOKE_API_CALLED")
    data = r.json()
    json.dump(data, open("data/joke.json", "w"), indent=2)
    open("data/joke.txt", "w").write(data["joke"])
    log("RAW_SAVED=joke.json")
    return data

@app.post("/card/draw")
def card(x_webhook_token: str | None = Header(default=None)):
    check_token(x_webhook_token)
    log("WEBHOOK_RECEIVED=/card/draw")
    base = "https://deckofcardsapi.com/api/deck"
    deck = requests.get(f"{base}/new/shuffle/?deck_count1", timeout=10).json()
    draw = requests.get(f"{base}/{deck['deck_id']}/draw/?count=1", timeout=10).json()
    log("CARD_API_CALLED")
    json.dump(draw, open("data/card.json", "w"), indent=2)
    c = draw["cards"][0]
    open("data/card.txt", "w").write(f"{c['value']} of {c['suit']}")
    log("RAW_SAVED=card.json")
    return {"value": c["value"], "suit": c["suit"], "code": c["code"]}

from netmiko import ConnectHandler

DEVICE = dict(device_type="cisco_ios", host=os.getenv("DEV_HOST"),
              username=os.getenv("DEV_USER"), password=os.getenv("DEV_PASS"), port=22)

@app.post("/device/command")
def device_command(x_webhook_token: str | None = Header(default=None)):
    check_token(x_webhook_token)
    log("WEBHOOK_RECEIVED=/device/command")
    with ConnectHandler(**DEVICE) as conn:
        log("CONNECT_OK: NETMIKO")
        out = conn.send_command("show version")
    log("NETWORK_DEVICE_CALLED")
    open("data/device_cmd.txt", "w").write(out)
    return {"status": "ok", "lines": len(out.splitlines())}

@app.post("/restconf/system")
def restconf(x_webhook_token: str | None = Header(default=None)):
    check_token(x_webhook_token)
    log("WEBHOOK_RECEIVED=/restconf/system")
    url = f"https://{DEVICE['host']}/restconf/data/Cisco-IOS-XE-native:native/hostname"
    r = requests.get(url, auth=(DEVICE["username"], DEVICE["password"]),
                     headers={"Accept": "application/yang-data+json"}, verify=False, timeout=15)
    log("RESTCONF_CALLED")
    data = r.json()
    json.dump(data, open("data/restconf_system.json", "w"), indent=2)
    log("RAW_SAVED=restconf_system.json")
    return {"status": r.status_code, "data": data}

from ncclient import manager
import xmltodict

@app.post("/netconf/system")
def netconf(x_webhook_token: str | None = Header(default=None)):
    check_token(x_webhook_token)
    log("WEBHOOK_RECEIVED=/netconf/system")
    flt = '<filter><native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native"><hostname/></native></filter>'
    with manager.connect(host=DEVICE["host"], port=830, username=DEVICE["username"],
                         password=DEVICE["password"], hostkey_verify=False) as m:
        log("NETCONF_CALLED")
        xml = m.get_config(source="running", filter=("subtree", flt)).xml
    open("data/netconf_system.xml", "w").write(xml)
    log("RAW_SAVED=netconf_system.xml")
    return xmltodict.parse(xml)










































































































































































































































































































































































































































































































































