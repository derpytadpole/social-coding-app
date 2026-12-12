"""Announces a successful deployment in the team's Webex space."""
import os

import requests


def announce(member, feature, build):
    reply = requests.post(
        "https://webexapis.com/v1/messages",
        headers={"Authorization": f"Bearer {os.environ['WEBEX_TOKEN']}"},
        json={"roomId": os.environ["WEBEX_ROOM_ID"],
              "markdown": f"**{member}** deployed **{feature}** to main (build {build})."},
        timeout=10,
    )
    reply.raise_for_status()


if __name__ == "__main__":
    announce(os.environ["MEMBER"], os.environ["FEATURE"], os.environ["BUILD_NUMBER"])
    print("Announcement sent.")
