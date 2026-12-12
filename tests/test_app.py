import unittest
from unittest.mock import Mock, patch

import requests

from app import app


class VersionTests(unittest.TestCase):
    def test_both_versions(self):
        for ip, version in (("8.8.8.8", 4), ("2001:db8::1", 6)):
            with self.subTest(ip=ip):
                reply = app.test_client().get(f"/api/version/{ip}")
                self.assertEqual(reply.get_json()["version"], version)

    def test_invalid_address(self):
        reply = app.test_client().get("/api/version/hello")
        self.assertEqual(reply.status_code, 400)


class StatusTests(unittest.TestCase):
    def test_status(self):
        reply = app.test_client().get("/api/status")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.get_json(), {"status": "ok"})


class BinaryTests(unittest.TestCase):
    def test_valid_address(self):
        reply = app.test_client().get("/api/binary/192.168.1.10")
        self.assertEqual(
            reply.get_json()["binary"], "11000000.10101000.00000001.00001010"
        )

    def test_invalid_address(self):
        reply = app.test_client().get("/api/binary/hello")
        self.assertEqual(reply.status_code, 400)


class SubnetTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_valid_network(self):
        reply = self.client.get("/api/subnet/192.168.1.10/24")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.get_json()["network"], "192.168.1.0")
        self.assertEqual(reply.get_json()["broadcast"], "192.168.1.255")
        self.assertEqual(reply.get_json()["usable_hosts"], 254)

    def test_small_networks(self):
        for prefix, hosts in ((30, 2), (31, 2), (32, 1)):
            with self.subTest(prefix=prefix):
                reply = self.client.get(f"/api/subnet/10.0.0.0/{prefix}")
                self.assertEqual(reply.get_json()["usable_hosts"], hosts)

    def test_invalid_prefix(self):
        reply = self.client.get("/api/subnet/192.168.1.10/40")
        self.assertEqual(reply.status_code, 400)
        self.assertIn("error", reply.get_json())


class MaskTests(unittest.TestCase):
    def test_valid_prefix(self):
        reply = app.test_client().get("/api/mask/24")
        self.assertEqual(reply.get_json()["mask"], "255.255.255.0")

    def test_invalid_prefix(self):
        reply = app.test_client().get("/api/mask/33")
        self.assertEqual(reply.status_code, 400)


class LocationTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch("app.requests.get")
    def test_location_found(self, get):
        get.return_value = Mock(json=lambda: {"country_name": "Philippines", "city": "Manila"})
        reply = self.client.get("/api/location/8.8.8.8")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.get_json()["country"], "Philippines")
        self.assertEqual(reply.get_json()["city"], "Manila")

    @patch("app.requests.get", side_effect=requests.Timeout)
    def test_service_down(self, get):
        reply = self.client.get("/api/location/8.8.8.8")
        self.assertEqual(reply.status_code, 502)
        self.assertIn("error", reply.get_json())

    @patch("app.requests.get")
    def test_service_reports_error(self, get):
        get.return_value = Mock(json=lambda: {"error": True, "reason": "RateLimited"})
        reply = self.client.get("/api/location/8.8.8.8")
        self.assertEqual(reply.status_code, 502)

    @patch("app.requests.get")
    def test_bad_addresses_are_not_looked_up(self, get):
        for ip in ("not-an-ip", "192.168.1.1"):
            with self.subTest(ip=ip):
                reply = self.client.get(f"/api/location/{ip}")
                self.assertEqual(reply.status_code, 400)
        get.assert_not_called()


class TypeTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_private_address(self):
        reply = self.client.get("/api/type/192.168.1.10")
        self.assertEqual(reply.get_json()["type"], "private")

    def test_public_address(self):
        reply = self.client.get("/api/type/8.8.8.8")
        self.assertEqual(reply.get_json()["type"], "public")

    def test_invalid_address(self):
        reply = self.client.get("/api/type/hello")
        self.assertEqual(reply.status_code, 400)


if __name__ == "__main__":
    unittest.main()
