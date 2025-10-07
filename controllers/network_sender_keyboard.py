import socket
import numpy as np
import argparse
from pynput import keyboard

from utils.ip_helper import create_socket_connection 

pressed = set()

def on_press(key):
    try:
        pressed.add(key.char)
    except AttributeError:
        if key == keyboard.Key.esc:
            pressed.add('esc')

def on_release(key):
    try:
        pressed.discard(key.char)
    except AttributeError:
        if key == keyboard.Key.esc:
            pressed.discard('esc')

def controller(pi_ip, pi_port, accel = 0.002, bound=4, return_to_zero=False):

    s = create_socket_connection()

    server = (pi_ip, pi_port)
    momentum = np.array([0.,0.,1.,0.]) # Control [x,z,y,quit] telemetry
    close = False
    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()  # non-blocking
    while not close:
        moved = False
        if 'w' in pressed:
            momentum[0] = min(momentum[0]+accel, bound)
            moved = True
        if 's' in pressed:
            momentum[0] = max(momentum[0]-accel, -bound)
            moved = True
        if 'a' in pressed:
            momentum[1] = max(momentum[1]-accel, -bound)
            moved = True
        if 'd' in pressed:
            momentum[1] = min(momentum[1]+accel, bound)
            moved = True
        if 'p' in pressed or 'esc' in pressed:
            momentum[3] = 1
            close = True
            moved = True

        # Not controlling the robot will slowly come to a stop
        if return_to_zero and not moved:
            moved = True
            if momentum[0] > 0:
                momentum[0] = momentum[0]-accel
            elif momentum[0] < 0:
                momentum[0] = momentum[0]+accel
            if momentum[1] > 0:
                momentum[1] = momentum[1]-accel
            elif momentum[1] < 0:
                momentum[1] = momentum[1]+accel
        if moved:
            s.sendto(momentum.tobytes(), server)
            print(momentum)
    s.close()
    listener.stop()
    listener.join()

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('pi_ip')
    parser.add_argument('pi_port', type=int) 
    parser.add_argument('--accel', type=float, default=0.002)
    parser.add_argument('--bound', type=int, default=4)
    parser.add_argument('--return_to_zero', action='store_true')
    args = parser.parse_args()

    controller(args.pi_ip, args.pi_port, args.accel, args.bound, args.return_to_zero)