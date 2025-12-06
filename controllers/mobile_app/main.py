from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.properties import StringProperty, ListProperty
from kivy.clock import Clock
from kivy.config import ConfigParser
from kivy.uix.settings import Settings
from DraggableCircle import DraggableCircle
#import socket
import numpy as np
#import argparse
from ip_helper import create_socket_connection 
from kivy.uix.screenmanager import ScreenManager, Screen

from MJpegViewer import MjpegViewer




class DeviceScreen(Screen):
    device_name = StringProperty("")
    logs = ListProperty([])

    

    def __init__(self, **kwargs):
        super(DeviceScreen, self).__init__(**kwargs)
        self.initUI()
    
    def initUI(self):
        #self.layout = BoxLayout(orientation='vertical')

        #self.header = BoxLayout(size_hint_y=None, height=50)
        #self.device_label = Label(text=str(self.momentum[0]) + ',' + str(self.momentum[1]), font_size=24)
        #self.connect_button = Button(text="Stop", size_hint_x=None, width=100)
        #self.connect_button.bind(on_release=self.Stop)
        #self.header.add_widget(self.device_label)
        #self.header.add_widget(self.connect_button)
        app = App.get_running_app()
        
        robot_url = app.config.get('network', 'robot_url')
        robot_port = int(app.config.get('network', 'robot_port'))
        
        
        #self.settings.bind(on_config_change=self.on_config_change)
        #self.add_widget(settings)

        #self.floatlayout = FloatLayout()
        try:
            self.s = create_socket_connection()
            self.server = (robot_url, robot_port)
        except Exception as X:
            print(X)
        # Not controlling the robot will slowly come to a stop
        self.momentum = np.array([0.,0.,1.,0.]) # Control [x,z,y,quit] telemetry
        self.moved = False
        self.bound = 4
        self.accel = 0.02
        self.return_to_zero = False

        self.layout = BoxLayout(orientation='vertical')
        self.device_label = Label(text="0,0", font_size=24)
        self.server_status_label = Label(text="Not connected", font_size=24)
        self.settings_button = Button(text="Open Settings")
        self.settings_button.bind(on_release=self.on_settings)
        self.connect_button = Button(text="Stop", size_hint_x=None, width=100)
        self.connect_button.bind(on_release=self.Stop)

        self.mjpegViewer = MjpegViewer()
        self.mjpegViewer.url = f"http://{robot_url}:8000/stream.mjpg"
        self.mjpegViewer.start()

        self.layout.add_widget(self.mjpegViewer)
        self.header = BoxLayout(size_hint_y=None, height=50)

        self.header.add_widget(self.server_status_label)
        self.header.add_widget(self.device_label)
        self.header.add_widget(self.settings_button)
        self.header.add_widget(self.connect_button)
        self.layout.add_widget(self.header)

        # add layout first (bottom layer)
        self.add_widget(self.layout)

        # add circle LAST → top layer → receives touches
        self.c1 = DraggableCircle(radius=80, size_hint=(None, None))
        self.c1.center = (self.width*2, self.height*2)
        self.c1.bind(center=self.update_momentum)

        print(self.center)
        print(self.width)
        print(self.height)
        
        self.add_widget(self.c1)

        Clock.schedule_once(self.center_circle, 1)

    def on_settings(self, *args):
        app = App.get_running_app()
        app.open_settings()
    #    return super().on_pre_enter(*args)


    def center_circle(self, *args):
        self.c1.center = self.center  # center of the Screen

    def update_momentum(self, instance, value):
        x_norm = (self.c1.center_x - self.width / 2) / (self.width / 2)
        y_norm = (self.c1.center_y - self.height / 2) / (self.height / 2)

        self.momentum[0] = max(min(y_norm * self.bound, self.bound), -self.bound)
        self.momentum[1] = max(min(x_norm * self.bound, self.bound), -self.bound)
        try:
            self.s.sendto(self.momentum.tobytes(), self.server)
            self.server_status_label.text = "Connected"
        except Exception as X:
            print(X)
            self.server_status_label.text = str(X)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        print(self.momentum)

    def Stop(self, instance):
        self.momentum[0] = 0
        self.momentum[1] = 0
        try:
            self.s.sendto(self.momentum.tobytes(), self.server)
            self.server_status_label.text = "Connected"
        except Exception as X:
            print(X)
            self.server_status_label.text = str(X)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        self.center_circle()
        print(self.momentum)

    
            
        

    

class MainApp(App):
    def build(self):
        sm = ScreenManager()
        self.device_screen = DeviceScreen(name='robot')
        self.device_screen.device_name = "Robot Controller"
        sm.add_widget(self.device_screen)
        return sm
    def build_config(self, config):
        config.setdefaults('network', {
            'robot_url': 'robot.home',
            'robot_port': '5000',
        })
        return config
    def build_settings(self, settings):
        settings_json = '''
            [
                {
                    "type": "title",
                    "title": "Network Settings"
                },
                {
                    "type": "string",
                    "title": "Robot URL",
                    "desc": "Enter the robot base URL",
                    "section": "network",
                    "key": "robot_url"
                },
                {
                    "type": "string",
                    "title": "Robot Port",
                    "desc": "Enter the port number",
                    "section": "network",
                    "key": "robot_port"
                }
            ]
            '''

        return settings.add_json_panel('network', self.config,  data=settings_json)

    def on_config_change(self, config, section, key, value):
        if section == 'network':
            if key == 'robot_url' or key == 'robot_port':
                robot_url = self.config.get('network', 'robot_url')
                robot_port = int(self.config.get('network', 'robot_port'))
                try:
                    self.device_screen.s = create_socket_connection()
                    self.device_screen.server = (robot_url, robot_port)
                    self.device_screen.server_status_label.text = "Reonnected"
                    self.device_screen.mjpegViewer.stop()
                    self.device_screen.mjpegViewer.url = f"http://{robot_url}:8000/stream.mjpg"
                    self.device_screen.mjpegViewer.start()
                except Exception as X:
                    print(X)
                    self.device_screen.server_status_label.text = str(X)
    
if __name__ == '__main__':
    MainApp().run()
    