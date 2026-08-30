#!/usr/bin/env python3
"""Dump the dé Wallbox Data Points via tinytuya.

Usage:
    DEVICE_ID=xxx DEVICE_IP=192.168.x.x LOCAL_KEY=xxx python3 dump_dps.py

Or edit the variables below. NEVER commit this file with your key in it.
"""
import json
import os

import tinytuya

DEVICE_ID = os.environ.get("DEVICE_ID", "YOUR_DEVICE_ID")
DEVICE_IP = os.environ.get("DEVICE_IP", "192.168.x.x")
LOCAL_KEY = os.environ.get("LOCAL_KEY", "YOUR_LOCAL_KEY")
VERSION = 3.5

d = tinytuya.Device(DEVICE_ID, DEVICE_IP, LOCAL_KEY, version=VERSION)
d.set_socketTimeout(10)
status = d.status()
print(json.dumps(status, indent=2, ensure_ascii=False))
