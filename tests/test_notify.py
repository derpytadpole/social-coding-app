import os
import unittest
from unittest.mock import patch

import requests

from notify import announce


@patch.dict(os.environ, {"WEBEX_TOKEN": "test-token", "WEBEX_ROOM_ID": "test-room"})
@patch("notify.requests.post")
class AnnounceTests(unittest.TestCase):
    def test_message_names_member_and_feature(self, post):
        announce("Member A", "Subnet calculator", "12")
        sent = post.call_args.kwargs
        self.assertEqual(sent["json"]["roomId"], "test-room")
        self.assertIn("Member A", sent["json"]["markdown"])
        self.assertIn("Subnet calculator", sent["json"]["markdown"])
        self.assertEqual(sent["headers"]["Authorization"], "Bearer test-token")

    def test_rejected_message_fails_the_build(self, post):
        post.return_value.raise_for_status.side_effect = requests.HTTPError
        with self.assertRaises(requests.HTTPError):
            announce("Member A", "Subnet calculator", "12")


if __name__ == "__main__":
    unittest.main()
