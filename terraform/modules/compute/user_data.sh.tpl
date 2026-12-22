#!/bin/bash
set -eux
dnf install -y docker
systemctl enable --now docker
docker pull ${docker_image}
docker run -d --name devops-app --restart unless-stopped -p ${app_port}:5000 ${docker_image}
