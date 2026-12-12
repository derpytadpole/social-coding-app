FROM jenkins/jenkins:lts-jdk21

# The pipeline needs Python, which the official image does not include.
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv \
 && rm -rf /var/lib/apt/lists/*
USER jenkins

RUN jenkins-plugin-cli --plugins workflow-aggregator github-branch-source credentials-binding
