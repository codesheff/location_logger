import socket

import httpx

PUBLIC_IP_URL = "https://api.ipify.org"
REQUEST_TIMEOUT = 5


def get_local_ip() -> str:
    """Return the local IP address by connecting to an external address."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]


def get_public_ip() -> str:
    """Return the public IP address via an external service."""
    response = httpx.get(PUBLIC_IP_URL, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.text.strip()


def get_ips() -> tuple[str, str]:
    """Return (local_ip, public_ip)."""
    return get_local_ip(), get_public_ip()
