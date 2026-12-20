#!/usr/bin/env python3
"""Verify the local HTTPS gateway without bypassing certificate validation."""
import ipaddress
import json
import os
from pathlib import Path
import ssl
import subprocess
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    host = ipaddress.IPv4Address(os.environ["ROADTALK_LAN_HOST"])
    if not any(host in ipaddress.IPv4Network(net) for net in (
        "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8"
    )):
        raise ValueError("Use a private IPv4 LAN address or loopback for CI")
    config = json.loads(subprocess.check_output([
        "docker", "compose", "-f", "compose.yaml", "-f", "compose.lan.yaml",
        "--env-file", os.environ.get("ENV_FILE", ".env"), "config", "--format", "json"
    ], text=True))
    gateway = config["services"]["gateway"]
    port = int(gateway["environment"]["ROADTALK_LAN_HTTPS_PORT"])
    if not 1 <= port <= 65535:
        raise ValueError("Invalid HTTPS port")
    origin = f"https://{host}:{port}"
    expected = f"wss://{host}:{port}/livekit"
    if config["services"]["backend"]["environment"]["ROADTALK_PTT_LIVEKIT_URL"] != expected:
        raise ValueError("LAN signaling URL does not match the HTTPS gateway")
    ca = Path(".local/roadtalk-local-ca.crt")
    if not ca.is_file():
        raise ValueError("Export the local CA with make lan-ca first")
    context = ssl.create_default_context(cafile=str(ca))
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({}), NoRedirect(),
        urllib.request.HTTPSHandler(context=context),
    )
    for path in ("/health/live", "/health/ready", "/"):
        with opener.open(origin + path, timeout=10) as response:
            if response.status != 200:
                raise ValueError("Unexpected HTTP status: " + path)
            if path.startswith("/health/"):
                json.load(response)
        print(path + " passed")
    print("LAN HTTPS gateway passed: " + origin)
    print("Device certificate trust, WebRTC and audio require separate testing.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        raise SystemExit("LAN smoke failed: " + str(exc)) from None
