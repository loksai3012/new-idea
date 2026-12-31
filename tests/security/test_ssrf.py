import pytest

from app.services.url_security import UnsafeDestinationError, validate_destination_url


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/webhook",
        "ftp://example.com/webhook",
        "https://10.0.0.1/webhook",
        "https://169.254.169.254/latest/meta-data",
    ],
)
def test_ssrf_urls(url):
    with pytest.raises(UnsafeDestinationError):
        validate_destination_url(url)
