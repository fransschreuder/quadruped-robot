#!/bin/sh
#sudo docker run --privileged -v /dev/bus/usb:/dev/bus/usb -v /home/franss/.buildozer-cache/:/home/user/.buildozer -v $(pwd):/home/user/hostcwd kivy/buildozer android debug
#sudo docker run --privileged -v /dev/bus/usb:/dev/bus/usb -v $(pwd):/home/user/hostcwd kivy/buildozer android debug
#sudo docker run --privileged --interactive --tty --rm -v $(pwd):/home/user/hostcwd kivy/buildozer android debug
#sudo docker run --mount type=bind,src=$(pwd),dst=/app -it --privileged -v /dev:/dev docker.io/library/ubuntu:22.04 bash
sudo docker run -v $HOME/.buildozer:/root/.buildozer -v $(pwd):/app --privileged -v /dev:/dev docker.io/library/ubuntu:22.04 /app/build.sh

