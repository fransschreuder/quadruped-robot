#!/bin/sh
apt update
apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
pip install buildozer
pip install Cython==0.29.33
cd /app
buildozer android debug deploy run
