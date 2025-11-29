from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.properties import NumericProperty, StringProperty, ListProperty
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.graphics import Color, Ellipse
from kivy.uix.floatlayout import FloatLayout
import socket
import numpy as np
import argparse
from ip_helper import create_socket_connection 
from kivy.uix.screenmanager import ScreenManager, Screen


class DraggableCircle(Widget):
    radius = NumericProperty(5)
    color = ListProperty([0, 1, 0, 1])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.size = (self.radius * 2, self.radius * 2)

        with self.canvas:
            self._color_instr = Color(*self.color)
            self._ellipse = Ellipse(pos=self.pos, size=self.size)

        self.bind(pos=self._update_graphics)
        self.bind(size=self._update_graphics)
        self.bind(color=self._update_color)

        # Force graphic sync after widget is positioned by parent
        Clock.schedule_once(lambda dt: self._update_graphics())

    def _update_graphics(self, *args):
        self._ellipse.pos = self.pos
        self._ellipse.size = self.size

    def _update_color(self, *args):
        self._color_instr.rgba = self.color

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            return True
        return False

    def on_touch_move(self, touch):
        if touch.grab_current is self:
            self.center = touch.pos
            return True
        return False

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            return True
        return False

    
        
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

        #self.floatlayout = FloatLayout()

        self.s = create_socket_connection()
        self.server = ('robot.local', 5000)
        # Not controlling the robot will slowly come to a stop
        self.momentum = np.array([0.,0.,1.,0.]) # Control [x,z,y,quit] telemetry
        self.moved = False
        self.bound = 4
        self.accel = 0.02
        self.return_to_zero = False

        self.layout = BoxLayout(orientation='vertical')
        self.header = BoxLayout(size_hint_y=None, height=50)
        self.device_label = Label(text="0,0", font_size=24)
        self.connect_button = Button(text="Stop", size_hint_x=None, width=100)
        self.connect_button.bind(on_release=self.Stop)

        self.header.add_widget(self.device_label)
        self.header.add_widget(self.connect_button)
        self.layout.add_widget(self.header)

        # add layout first (bottom layer)
        self.add_widget(self.layout)

        # add circle LAST → top layer → receives touches
        self.c1 = DraggableCircle(radius=30, size_hint=(None, None))
        self.c1.center = (self.width*2, self.height*2)
        self.c1.bind(center=self.update_momentum)

        print(self.center)
        print(self.width)
        print(self.height)
        
        self.add_widget(self.c1)

        Clock.schedule_once(self.center_circle, 1)

    def center_circle(self, *args):
        self.c1.center = self.center  # center of the Screen

    def update_momentum(self, instance, value):
        x_norm = (self.c1.center_x - self.width / 2) / (self.width / 2)
        y_norm = (self.c1.center_y - self.height / 2) / (self.height / 2)

        self.momentum[0] = max(min(y_norm * self.bound, self.bound), -self.bound)
        self.momentum[1] = max(min(x_norm * self.bound, self.bound), -self.bound)

        self.s.sendto(self.momentum.tobytes(), self.server)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        print(self.momentum)

    def Stop(self, instance):
        self.momentum[0] = 0
        self.momentum[1] = 0
        self.s.sendto(self.momentum.tobytes(), self.server)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        self.center_circle()
        print(self.momentum)

    def Up(self, instance):
        self.momentum[0] = min(self.momentum[0]+self.accel, self.bound)
        self.s.sendto(self.momentum.tobytes(), self.server)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        print(self.momentum)   

    def Left(self, instance):
        self.momentum[1] = max(self.momentum[1]-self.accel, -self.bound)
        self.s.sendto(self.momentum.tobytes(), self.server)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        print(self.momentum)   
        
    def Right(self, instance):
        self.momentum[1] = min(self.momentum[1]+self.accel, self.bound)
        self.s.sendto(self.momentum.tobytes(), self.server)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        print(self.momentum)   

    def Down(self, instance):
        self.momentum[0] = max(self.momentum[0]-self.accel, -self.bound)
        self.s.sendto(self.momentum.tobytes(), self.server)
        self.device_label.text = str(self.momentum[0]) + ',' + str(self.momentum[1])
        print(self.momentum)   

    
            
        

    

class MainApp(App):
    def build(self):
        sm = ScreenManager()
        device_screen = DeviceScreen(name='robot')
        device_screen.device_name = "Robot Controller"
        sm.add_widget(device_screen)
        return sm
    
if __name__ == '__main__':
    MainApp().run()