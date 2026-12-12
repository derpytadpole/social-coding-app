"""Basic REST API script. Each team member adds one endpoint."""
import ipaddress

import requests
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/api/version/<ip>")
def version(ip):
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return jsonify(error="Invalid IP address"), 400
    return jsonify(ip=str(address), version=address.version)


@app.get("/api/status")
def status():
    return jsonify(status="ok")


@app.get("/api/binary/<ip>")
def binary(ip):
    try:
        address = ipaddress.IPv4Address(ip)
    except ValueError:
        return jsonify(error="Invalid IPv4 address"), 400
    parts = [f"{part:08b}" for part in address.packed]
    return jsonify(ip=str(address), binary=".".join(parts))


@app.get("/api/subnet/<ip>/<int:prefix>")
def subnet(ip, prefix):
    try:
        net = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
    except ValueError:
        return jsonify(error="Invalid IPv4 network"), 400
    total = net.num_addresses
    return jsonify(
        network=str(net.network_address),
        broadcast=str(net.broadcast_address),
        # /31 and /32 networks have no separate network and broadcast address.
        usable_hosts=total - 2 if prefix < 31 else total,
    )



@app.get("/api/mask/<int:prefix>")
def mask(prefix):
    if prefix > 32:
        return jsonify(error="Prefix must be from 0 to 32"), 400
    net = ipaddress.IPv4Network(f"0.0.0.0/{prefix}")
    return jsonify(prefix=prefix, mask=str(net.netmask))


@app.get("/api/location/<ip>")
def location(ip):
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return jsonify(error="Invalid IP address"), 400
    if not address.is_global:
        return jsonify(error="IP address must be public"), 400
    try:
        reply = requests.get(
            f"https://ipapi.co/{address}/json/",
            headers={"User-Agent": "social-coding-app"},
            timeout=5,
        )
        reply.raise_for_status()
        data = reply.json()
    except requests.RequestException:
        return jsonify(error="Location service unavailable"), 502
    # ipapi.co reports some errors with status 200 and an "error" field.
    if data.get("error"):
        return jsonify(error="Location service unavailable"), 502
    return jsonify(
        ip=str(address), country=data.get("country_name"), city=data.get("city")
    )


@app.get("/api/type/<ip>")
def ip_type(ip):
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return jsonify(error="Invalid IP address"), 400
    kind = "public" if address.is_global else "private"
    return jsonify(ip=str(address), type=kind)
