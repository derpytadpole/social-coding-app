# Social Coding Collaboration App

A small REST API that the team extends through GitHub. Jenkins tests every change, deploys `main`, and announces in Webex who deployed which feature.

| Endpoint | Returns |
| --- | --- |
| `GET /api/status` | `ok` when the API is running |
| `GET /api/subnet/<ip>/<prefix>` | Network, broadcast address and usable hosts (IPv4) |
| `GET /api/location/<ip>` | Country and city of a public IP address, from ipapi.co |
| `GET /api/type/<ip>` | Whether an IP address is private or public |
| `GET /api/version/<ip>` | Whether an IP address is version 4 or version 6 |
| `GET /api/binary/<ip>` | An IPv4 address written in binary |
| `GET /api/mask/<prefix>` | The subnet mask for a prefix from 0 to 32 |

## Run it on Windows

```powershell
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python -m unittest discover -v
venv\Scripts\python -m flask --app app run
```

Then open http://127.0.0.1:5000/api/status.

## Add a feature

1. Set your name once, because Jenkins announces it: `git config user.name "Your Name"`.
2. Create a branch: `git switch -c feature/<short-name>`.
3. Add one endpoint to `app.py` and its tests to `tests/test_app.py`. Mock any external API.
4. Push the branch and open a pull request. The title should name the feature.
5. After one approval and a passing Jenkins check, choose **Squash and merge**.

## Set up GitHub

1. In **Settings > General > Pull Requests**, allow only squash merging and set the default commit message to the pull request title.
2. Protect `main`: require a pull request, one approval and the Jenkins status check. The check appears in the list after Jenkins has run once on a pull request.

## Set up Webex

1. Create a bot at https://developer.webex.com/my-apps and copy its access token.
2. Add the bot to the team's Webex space.
3. Get the space's room ID from https://developer.webex.com/docs/api/v1/rooms/list-rooms.

Never commit the token.

## Set up Jenkins

Jenkins must run on Linux with `git`, `python3` and `python3-venv` installed. The official Jenkins Docker image does not include Python.

To run it in Docker with Python and the plugins already installed:

```
docker compose -f jenkins/compose.yaml up -d --build
```

Jenkins opens at http://localhost:8080 and the deployed API at http://localhost:5001. Use `stop` instead of `up -d --build` to stop it; its data is kept. The deployed API does not restart with Jenkins, so run the `main` build again after a restart.

1. Install the Pipeline, GitHub Branch Source and Credentials Binding plugins (skip this with Docker).
2. Add two **Secret text** credentials: `webex-token` and `webex-room-id`.
3. Add a GitHub token as a **Username with password** credential, so that Jenkins can read the repository and report results.
4. Create a **Multibranch Pipeline**, choose **GitHub** as the branch source and select the repository.
5. Turn on **Periodically if not otherwise run** and pick a short interval.

`deploy.sh` runs the API on `127.0.0.1:5000` from `~/social-coding-live`. Set `HOST`, `PORT` or `DEPLOY_DIR` in Jenkins to change that. A deployment that fails its status check is not announced, and the previous version is not restored. Each deployment adds a `release-` folder there, so remove old ones now and then.
