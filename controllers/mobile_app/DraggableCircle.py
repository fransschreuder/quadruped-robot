from kivy.properties import NumericProperty, ListProperty
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.graphics import Color, Ellipse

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