from unittest.mock import patch, MagicMock

from location_logger.ip_resolver import get_local_ip, get_public_ip, get_ips


def test_get_local_ip():
    mock_socket = MagicMock()
    mock_socket.__enter__ = MagicMock(return_value=mock_socket)
    mock_socket.__exit__ = MagicMock(return_value=False)
    mock_socket.getsockname.return_value = ("192.168.1.100", 12345)

    with patch("location_logger.ip_resolver.socket.socket", return_value=mock_socket):
        result = get_local_ip()

    assert result == "192.168.1.100"
    mock_socket.connect.assert_called_once_with(("8.8.8.8", 80))


def test_get_public_ip():
    mock_response = MagicMock()
    mock_response.text = "  203.0.113.50\n"

    with patch("location_logger.ip_resolver.httpx.get", return_value=mock_response) as mock_get:
        result = get_public_ip()

    assert result == "203.0.113.50"
    mock_get.assert_called_once()
    mock_response.raise_for_status.assert_called_once()


def test_get_public_ip_failure():
    with patch("location_logger.ip_resolver.httpx.get", side_effect=Exception("timeout")):
        try:
            get_public_ip()
            assert False, "Should have raised"
        except Exception as e:
            assert "timeout" in str(e)


def test_get_ips():
    with (
        patch("location_logger.ip_resolver.get_local_ip", return_value="10.0.0.1"),
        patch("location_logger.ip_resolver.get_public_ip", return_value="1.2.3.4"),
    ):
        local, public = get_ips()

    assert local == "10.0.0.1"
    assert public == "1.2.3.4"
