import ipaddress
import socket
from urllib.parse import urlparse

from app.core.config import get_settings


class UnsafeDestinationError(ValueError):
    pass


def validate_destination_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise UnsafeDestinationError("Destination URL must use HTTP or HTTPS")
    if not parsed.hostname:
        raise UnsafeDestinationError("Destination URL must include a hostname")
    if parsed.username or parsed.password:
        raise UnsafeDestinationError("Destination URL must not include credentials")
    if parsed.port is not None and parsed.port == 0:
        raise UnsafeDestinationError("Invalid destination port")

    settings = get_settings()
    host = parsed.hostname.lower()
    dev_allowed = settings.allow_insecure_dev_urls and host in settings.dev_hosts
    if parsed.scheme != "https" and not dev_allowed:
        raise UnsafeDestinationError("Normal destinations require HTTPS")

    answers = resolve_and_validate_host(host, allow_dev=dev_allowed)
    if not answers:
        raise UnsafeDestinationError("Destination host did not resolve")


def resolve_and_validate_host(host: str, allow_dev: bool = False) -> list[str]:
    addresses: list[str] = []
    for answer in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM):
        address = str(answer[4][0])
        addresses.append(address)
        ip = ipaddress.ip_address(address)
        if not allow_dev and (
            ip.is_loopback
            or ip.is_private
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            raise UnsafeDestinationError("Destination resolves to a blocked IP address")
    return addresses
