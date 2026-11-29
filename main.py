import math
import random
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle, RoundedRectangle, Ellipse, Line, PushMatrix, PopMatrix, Rotate
from kivy.clock import Clock
from kivy.core.window import Window
from cars_data import CARS, MAPS, LANGS, NEON_COLORS, PAINT_COLORS
from save_data import save_progress, load_progress, reset_save
from make_icon import ensure_icon


try:
    from sound_fx import init_audio
    SFX = init_audio()
except Exception:
    SFX = {}

Window.size = (420, 760)


def play_sfx(name):
    snd = SFX.get(name)
    if snd:
        snd.play()


def render_jdm_body(cx, cy, w, h, car_data, nitro_active=False):
    x, y = cx - w / 2, cy - h / 2
    neon_item = NEON_COLORS[car_data["neon_idx"]]
    neon_col = neon_item
    body_type = car_data["body"]
    kit = car_data["kit_lvl"]

    Color(*neon_col)
    pad = 7 + kit * 2
    RoundedRectangle(pos=(x - pad, y - pad), size=(w + pad * 2, h + pad * 2), radius=(16, 16, 16, 16))

    Color(0.06, 0.06, 0.08, 1)
    tire_w = 6 + kit
    for wx, wy in [(x - tire_w + 1, y + h * 0.14), (x + w - 1, y + h * 0.14), (x - tire_w + 1, y + h * 0.68), (x + w - 1, y + h * 0.68)]:
        Rectangle(pos=(wx, wy), size=(tire_w, h * 0.2))

    if kit >= 1:
        Color(0.1, 0.1, 0.12, 1)
        Rectangle(pos=(x - 3, y + h * 0.12), size=(w + 6, h * 0.74))
        Rectangle(pos=(x - 2, y + h - 2), size=(w + 4, 6))

    Color(*car_data["color"])
    rad = (18, 18, 18, 18) if body_type in ("supra", "popup") else (8, 8, 8, 8)
    RoundedRectangle(pos=(x, y), size=(w, h), radius=rad)

    if kit >= 2:
        Color(0.95, 0.95, 0.98, 0.85)
        Rectangle(pos=(cx - w * 0.16, y + 4), size=(w * 0.11, h - 8))
        Rectangle(pos=(cx + w * 0.05, y + 4), size=(w * 0.11, h - 8))

    Color(0.09, 0.13, 0.2, 1)
    if body_type == "hatch":
        RoundedRectangle(pos=(x + w * 0.14, y + h * 0.48), size=(w * 0.72, h * 0.24), radius=(6, 6, 6, 6))
        RoundedRectangle(pos=(x + w * 0.16, y + h * 0.08), size=(w * 0.68, h * 0.16), radius=(4, 4, 4, 4))
    elif body_type == "roadster":
        RoundedRectangle(pos=(x + w * 0.14, y + h * 0.50), size=(w * 0.72, h * 0.18), radius=(6, 6, 6, 6))
        Color(0.14, 0.14, 0.16, 1)
        RoundedRectangle(pos=(x + w * 0.18, y + h * 0.24), size=(w * 0.64, h * 0.24), radius=(6, 6, 6, 6))
    elif body_type == "sedan":
        RoundedRectangle(pos=(x + w * 0.13, y + h * 0.46), size=(w * 0.74, h * 0.22), radius=(5, 5, 5, 5))
        RoundedRectangle(pos=(x + w * 0.14, y + h * 0.18), size=(w * 0.72, h * 0.22), radius=(5, 5, 5, 5))
    else:
        RoundedRectangle(pos=(x + w * 0.14, y + h * 0.50), size=(w * 0.72, h * 0.22), radius=(8, 8, 8, 8))
        RoundedRectangle(pos=(x + w * 0.16, y + h * 0.15), size=(w * 0.68, h * 0.14), radius=(6, 6, 6, 6))

    if body_type == "rally":
        Color(0.08, 0.09, 0.11, 1)
        Rectangle(pos=(cx - w * 0.18, y + h * 0.76), size=(w * 0.36, h * 0.1))
    elif body_type == "gtr":
        Color(0.08, 0.09, 0.11, 1)
        Rectangle(pos=(x + w * 0.2, y + h * 0.78), size=(w * 0.16, h * 0.09))
        Rectangle(pos=(x + w * 0.64, y + h * 0.78), size=(w * 0.16, h * 0.09))

    if body_type == "popup":
        Color(0.95, 0.95, 0.95, 1)
        Rectangle(pos=(x + w * 0.14, y + h - 8), size=(w * 0.2, 8))
        Rectangle(pos=(x + w * 0.66, y + h - 8), size=(w * 0.2, 8))
        Color(1, 1, 0.85, 1)
        Rectangle(pos=(x + w * 0.16, y + h - 3), size=(w * 0.16, 4))
        Rectangle(pos=(x + w * 0.68, y + h - 3), size=(w * 0.16, 4))
    else:
        Color(1, 1, 0.85, 0.95)
        Rectangle(pos=(x + w * 0.12, y + h - 5), size=(w * 0.22, 5))
        Rectangle(pos=(x + w * 0.66, y + h - 5), size=(w * 0.22, 5))

    if body_type in ("supra", "gtr", "rally") or kit >= 1:
        Color(0.07, 0.07, 0.09, 1)
        wing_w = w + 6 + kit * 2
        Rectangle(pos=(cx - wing_w / 2, y + 3), size=(wing_w, 7))

    if nitro_active:
        Color(0.15, 0.85, 1.0, 0.92)
        Rectangle(pos=(x + w * 0.22, y - 22), size=(7, 22))
        Rectangle(pos=(x + w * 0.64, y - 22), size=(7, 22))
class SteeringWheel(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.angle = 0.0
        self.steer_val = 0.0
        self.grabbed = False
        self.bind(pos=self.redraw, size=self.redraw)
        Clock.schedule_interval(self.return_center, 1.0 / 60.0)

    def return_center(self, dt):
        if not self.grabbed and abs(self.angle) > 0.5:
            self.angle *= 0.82
            self.steer_val = -self.angle / 90.0
            self.redraw()
        elif not self.grabbed:
            self.angle = 0.0
            self.steer_val = 0.0

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.grabbed = True
            self.update_angle(touch)
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.grabbed:
            self.update_angle(touch)
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if self.grabbed:
            self.grabbed = False
            return True
        return super().on_touch_up(touch)

    def update_angle(self, touch):
        dx = touch.x - self.center_x
        dy = touch.y - self.center_y
        raw = math.degrees(math.atan2(dy, dx)) - 90.0
        if raw < -180:
            raw += 360
        self.angle = max(-90.0, min(90.0, raw))
        self.steer_val = -self.angle / 90.0
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()
        if self.width == 0:
            return
        r = min(self.width, self.height) * 0.44
        cx, cy = self.center_x, self.center_y
        with self.canvas:
            PushMatrix()
            Rotate(angle=self.angle, origin=(cx, cy))
            Color(0.12, 0.14, 0.18, 0.85)
            Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
            Color(0.2, 0.85, 1.0, 0.9)
            Line(circle=(cx, cy, r), width=4.0)
            Color(0.3, 0.35, 0.42, 1)
            Line(points=[cx - r + 4, cy, cx + r - 4, cy], width=5.0)
            Line(points=[cx, cy, cx, cy - r + 4], width=5.0)
            Color(0.95, 0.25, 0.25, 1)
            Rectangle(pos=(cx - 4, cy + r - 10), size=(8, 10))
            Color(0.15, 0.17, 0.22, 1)
            Ellipse(pos=(cx - 16, cy - 16), size=(32, 32))
            PopMatrix()


class CarPreview(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.car_data = CARS
        self.bind(pos=self.redraw, size=self.redraw)

    def set_car(self, data):
        self.car_data = data
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()
        if self.width == 0 or self.height == 0:
            return
        with self.canvas:
            render_jdm_body(self.center_x, self.center_y, 74, 134, self.car_data, False)


class LAStreetRace(Widget):
    def __init__(self, car_data, map_data, mode_idx, wheel, on_exit, **kwargs):
        super().__init__(**kwargs)
        self.car_data = car_data
        self.map_data = map_data
        self.mode_idx = mode_idx
        self.wheel = wheel
        self.on_exit = on_exit

        self.car_x = 0.5
        self.car_y = 0.22
        self.car_w = 50
        self.car_h = 92
        self.nitro = False
        self.nitro_fuel = 100.0
        self.shield_t = 0.0
        self.crash_t = 0.0
        self.sparks = []

        chip_bonus = (car_data.get("chip_lvl", 1) - 1) * 35.0
        self.base_speed = car_data["speed"] + (car_data["engine_lvl"] - 1) * 45.0 + chip_bonus
        self.handling = car_data["handling"] + (car_data["tire_lvl"] - 1) * 0.15
        self.nitro_mult = car_data["nitro"] + (car_data.get("chip_lvl", 1) - 1) * 0.12

        self.speed = self.base_speed
        self.cur_mph = 0
        self.cash_earned = 0
        self.game_over = False
        self.line_offset = 0.0
        self.traffic = []
        self.cash_pickups = []
        self.palms = [{"side": random.choice([0.05, 0.95]), "y": i * 160} for i in range(6)]
        self.spawn_timer = 0.0
        self.cash_timer = 1.5
        self.siren_t = 0.0
        self.rival_y = 0.22
        self.rival_x = 0.65
        self.rival_spd = self.base_speed * 1.04
        self.event = Clock.schedule_interval(self.update, 1.0 / 60.0)
    def stop_game(self):
        self.event.cancel()
        self.on_exit(self.cash_earned)

    def on_touch_down(self, touch):
        if self.game_over:
            self.stop_game()
            return True
        return super().on_touch_down(touch)

    def trigger_crash(self, px, py):
        self.game_over = True
        self.crash_t = 0.65
        play_sfx("crash")
        for _ in range(28):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(120, 420)
            self.sparks.append({"x": px, "y": py, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd, "life": 0.6})

    def spawn_car(self):
        lanes = [0.22, 0.41, 0.59, 0.78]
        is_cop = (self.mode_idx == 1 and random.random() > 0.35)
        if is_cop:
            col = (0.08, 0.08, 0.1, 1)
            spd = random.uniform(210, 290)
            play_sfx("siren")
        else:
            col = random.choice([(0.85, 0.2, 0.2, 1), (0.85, 0.85, 0.88, 1), (0.95, 0.75, 0.15, 1), (0.2, 0.55, 0.85, 1)])
            spd = random.uniform(130, 220)
        self.traffic.append({"lane": random.choice(lanes), "y": self.height + 120, "spd": spd, "col": col, "cop": is_cop})

    def update(self, dt):
        if self.width == 0 or self.height == 0:
            return
        self.siren_t += dt * 10

        if self.crash_t > 0:
            self.crash_t = max(0.0, self.crash_t - dt)
            for s in list(self.sparks):
                s["x"] += s["vx"] * dt
                s["y"] += s["vy"] * dt
                s["life"] -= dt
                if s["life"] <= 0:
                    self.sparks.remove(s)

        if not self.game_over:
            use_nitro = self.nitro and self.nitro_fuel > 2.0
            if use_nitro:
                self.nitro_fuel = max(0.0, self.nitro_fuel - 36.0 * dt)
            else:
                self.nitro = False
                self.nitro_fuel = min(100.0, self.nitro_fuel + 15.0 * dt)

            if self.shield_t > 0:
                self.shield_t = max(0.0, self.shield_t - dt)

            cur_spd = self.speed * (self.nitro_mult if use_nitro else 1.0)
            self.cur_mph = int(cur_spd * 0.24)
            mult = 1.5 if self.mode_idx == 2 else 1.0
            self.cash_earned += int(cur_spd * dt * 0.05 * mult)
            self.speed = min(990.0, self.speed + 9.0 * dt)

            steer_input = self.wheel.steer_val
            self.car_x = max(0.18, min(0.82, self.car_x + steer_input * self.handling * 1.15 * dt))
            self.line_offset = (self.line_offset + cur_spd * dt) % 90

            if self.mode_idx == 2:
                self.rival_spd = min(985.0, self.rival_spd + 8.8 * dt)
                self.rival_y += ((self.rival_spd - cur_spd) * 0.0008) * dt * 60
                self.rival_y = max(0.05, min(0.85, self.rival_y))
                self.rival_x = 0.5 + math.sin(self.siren_t * 0.15) * 0.24

            for p in self.palms:
                p["y"] -= cur_spd * dt
                if p["y"] < -80:
                    p["y"] = self.height + 80
                    p["side"] = random.choice([0.05, 0.95])

            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_car()
                self.spawn_timer = max(0.42, 1.3 - (self.speed - 380) * 0.0014)

            self.cash_timer -= dt
            if self.cash_timer <= 0:
                p_type = random.choices(["cash", "nos", "shield"], weights=[0.55, 0.25, 0.20])[0]
                self.cash_pickups.append({"lane": random.choice([0.22, 0.41, 0.59, 0.78]), "y": self.height + 80, "type": p_type})
                self.cash_timer = random.uniform(1.8, 3.4)

            px, py = self.car_x * self.width, self.car_y * self.height
            for c in list(self.traffic):
                c["y"] -= (cur_spd - c["spd"]) * dt
                dx = abs(px - c["lane"] * self.width)
                dy = abs(py - c["y"])
                if dx < self.car_w * 0.82 and dy < self.car_h * 0.85:
                    if self.shield_t > 0:
                        self.cash_earned += 80
                        play_sfx("cash")
                        self.traffic.remove(c)
                        continue
                    else:
                        self.trigger_crash(px, py)
                elif not c.get("passed") and c["y"] < py - self.car_h * 0.6 and dx < self.car_w * 1.45:
                    c["passed"] = True
                    self.cash_earned += 50
                    play_sfx("cash")
                if c["y"] < -150:
                    self.traffic.remove(c)

            for m in list(self.cash_pickups):
                m["y"] -= cur_spd * 0.85 * dt
                if abs(px - m["lane"] * self.width) < self.car_w * 0.95 and abs(py - m["y"]) < self.car_h * 0.9:
                    pt = m.get("type", "cash")
                    if pt == "cash":
                        self.cash_earned += 100
                    elif pt == "nos":
                        self.nitro_fuel = min(100.0, self.nitro_fuel + 50.0)
                    elif pt == "shield":
                        self.shield_t = 5.0
                    play_sfx("cash")
                    self.cash_pickups.remove(m)
                elif m["y"] < -100:
                    self.cash_pickups.remove(m)

        self.draw_scene(self.nitro and self.nitro_fuel > 2.0)
    def draw_traffic_car(self, cx, cy, col, is_cop=False):
        w, h = self.car_w, self.car_h
        x, y = cx - w / 2, cy - h / 2
        Color(0.06, 0.06, 0.08, 1)
        for wx, wy in [(x - 4, y + 14), (x + w - 2, y + 14), (x - 4, y + h - 30), (x + w - 2, y + h - 30)]:
            Rectangle(pos=(wx, wy), size=(6, 18))
        Color(*col)
        RoundedRectangle(pos=(x, y), size=(w, h), radius=(10, 10, 10, 10))
        if is_cop:
            Color(0.95, 0.95, 0.95, 1)
            Rectangle(pos=(x + 2, y + h * 0.28), size=(w - 4, h * 0.36))
            Color(*(1, 0.1, 0.1, 1) if int(self.siren_t) % 2 == 0 else (0.1, 0.4, 1, 1))
            Rectangle(pos=(x + 8, y + h * 0.44), size=(w / 2 - 8, 5))
            Color(*(0.1, 0.4, 1, 1) if int(self.siren_t) % 2 == 0 else (1, 0.1, 0.1, 1))
            Rectangle(pos=(x + w / 2, y + h * 0.44), size=(w / 2 - 8, 5))
        Color(0.1, 0.14, 0.22, 1)
        RoundedRectangle(pos=(x + 7, y + h * 0.52), size=(w - 14, h * 0.22), radius=(6, 6, 6, 6))

    def draw_scene(self, nitro_on=False):
        self.canvas.clear()
        w, h = self.width, self.height
        rx, rw = w * 0.12, w * 0.76
        sx = random.uniform(-12, 12) * (self.crash_t / 0.65) if self.crash_t > 0 else 0
        sy = random.uniform(-12, 12) * (self.crash_t / 0.65) if self.crash_t > 0 else 0

        with self.canvas:
            Color(*self.map_data["side_color"])
            Rectangle(pos=(sx, sy), size=(w, h))
            Color(*self.map_data["road_color"])
            Rectangle(pos=(rx + sx, sy), size=(rw, h))

            for off in range(-90, int(h) + 90, 90):
                yp = off - self.line_offset + sy
                Color(*(self.map_data["curb_a"] if (off // 90) % 2 == 0 else self.map_data["curb_b"]))
                Rectangle(pos=(rx - 8 + sx, yp), size=(8, 45))
                Rectangle(pos=(rx + rw + sx, yp), size=(8, 45))
                Color(1, 1, 1, 0.45)
                for ld in [0.315, 0.5, 0.685]:
                    Rectangle(pos=(w * ld - 2 + sx, yp), size=(4, 42))

            for p in self.palms:
                px = p["side"] * w + sx
                Color(0.35, 0.22, 0.12, 1)
                Rectangle(pos=(px - 3, p["y"] - 20 + sy), size=(6, 40))
                Color(0.1, 0.55, 0.22, 1)
                Ellipse(pos=(px - 22, p["y"] + 8 + sy), size=(44, 24))

            for m in self.cash_pickups:
                mx, my = m["lane"] * w + sx, m["y"] + sy
                pt = m.get("type", "cash")
                if pt == "cash":
                    Color(0.15, 0.85, 0.3, 1)
                    RoundedRectangle(pos=(mx - 14, my - 9), size=(28, 18), radius=(4, 4, 4, 4))
                    Color(0.85, 1.0, 0.85, 1)
                    Rectangle(pos=(mx - 3, my - 9), size=(6, 18))
                elif pt == "nos":
                    Color(0.1, 0.75, 1.0, 1)
                    RoundedRectangle(pos=(mx - 9, my - 15), size=(18, 30), radius=(6, 6, 6, 6))
                elif pt == "shield":
                    Color(1.0, 0.82, 0.15, 1)
                    Ellipse(pos=(mx - 14, my - 14), size=(28, 28))

            for c in self.traffic:
                self.draw_traffic_car(c["lane"] * w + sx, c["y"] + sy, c["col"], c["cop"])

            if self.mode_idx == 2:
                self.draw_traffic_car(self.rival_x * w + sx, self.rival_y * h + sy, (0.95, 0.2, 0.75, 0.75), False)

            px, py = self.car_x * w + sx, self.car_y * h + sy
            if self.shield_t > 0:
                Color(1.0, 0.85, 0.2, 0.38)
                Ellipse(pos=(px - 44, py - 58), size=(88, 116))
            render_jdm_body(px, py, self.car_w, self.car_h, self.car_data, nitro_on)

            for s in self.sparks:
                Color(1.0, random.uniform(0.4, 0.9), 0.1, s["life"] / 0.6)
                Rectangle(pos=(s["x"], s["y"]), size=(6, 6))

            if self.crash_t > 0:
                Color(1.0, 0.1, 0.1, 0.35 * (self.crash_t / 0.65))
                Rectangle(pos=(0, 0), size=(w, h))

            Color(0.1, 0.12, 0.18, 0.85)
            Rectangle(pos=(w * 0.26, h * 0.895), size=(w * 0.48, 12))
            Color(0.1, 0.85, 1.0, 0.95)
            Rectangle(pos=(w * 0.26, h * 0.895), size=(w * 0.48 * (self.nitro_fuel / 100.0), 12))


class MenuBackground(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.blds = [(0.02, 0.14, 0.42), (0.18, 0.16, 0.56), (0.36, 0.13, 0.38), (0.51, 0.17, 0.62), (0.70, 0.14, 0.48), (0.85, 0.13, 0.35)]
        self.pulse = 0.0
        self.bind(pos=self.redraw, size=self.redraw)
        self.ev = Clock.schedule_interval(self.tick, 1.0 / 30.0)

    def tick(self, dt):
        self.pulse += dt * 2.5
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()
        w, h = self.width, self.height
        if w == 0 or h == 0:
            return
        with self.canvas:
            Color(0.05, 0.04, 0.12, 1)
            Rectangle(pos=(0, 0), size=(w, h))
            Color(0.25, 0.08, 0.38, 0.45)
            Rectangle(pos=(0, h * 0.35), size=(w, h * 0.35))
            Color(0.95, 0.25, 0.55, 0.22)
            Ellipse(pos=(w * 0.15, h * 0.42), size=(w * 0.7, w * 0.7))
            for bx, bw, bh in self.blds:
                Color(0.07, 0.08, 0.15, 1)
                Rectangle(pos=(w * bx, h * 0.38), size=(w * bw, h * bh))
                Color(0.1, 0.85, 1.0, 0.35)
                for r in range(4):
                    Rectangle(pos=(w * bx + 6, h * 0.42 + r * (h * bh * 0.18)), size=(w * bw - 12, 3))
            Color(0.09, 0.1, 0.14, 1)
            Rectangle(pos=(0, 0), size=(w, h * 0.40))
            Color(0.1, 0.85, 1.0, 0.25 + 0.1 * math.sin(self.pulse))
            Ellipse(pos=(w * 0.18, h * 0.46), size=(w * 0.64, 90))
            Color(0.9, 0.15, 0.6, 0.5)
            Rectangle(pos=(0, h * 0.395), size=(w, 3))
class LAStreetApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.root_box = self.bg = None
        self.car_idx = self.map_idx = self.mode_idx = 0
        self.sound_on = True
        self.cash, self.lang, self.prolog_done = load_progress(CARS, MAPS)

    def tr(self, key):
        return LANGS[self.lang][key]

    def sync_save(self):
        save_progress(self.cash, self.lang, self.prolog_done, CARS, MAPS)

    def build(self):
        self.title = "LA Midnight: JDM 2001"
        self.icon = ensure_icon()
        self.root_box = FloatLayout()
        if not self.prolog_done:
            self.show_prolog()
        else:
            self.show_menu()
        return self.root_box


    def setup_bg(self):
        if self.bg:
            self.bg.ev.cancel()
        self.root_box.clear_widgets()
        self.bg = MenuBackground()
        self.root_box.add_widget(self.bg)

    def show_prolog(self):
        self.setup_bg()
        box = BoxLayout(orientation="vertical", padding=24, spacing=16)
        box.add_widget(Label(text=self.tr("prolog_title"), font_size="20sp", bold=True, color=(0.2, 0.9, 1, 1), size_hint=(1, 0.16)))
        box.add_widget(Label(text=self.tr("prolog_text"), halign="center", font_size="15sp", line_height=1.35, color=(0.95, 0.95, 0.98, 1), size_hint=(1, 0.64)))
        btn = Button(text=self.tr("prolog_btn"), font_size="17sp", bold=True, size_hint=(1, 0.14), background_color=(0.1, 0.8, 0.45, 0.95))
        btn.bind(on_press=self.finish_prolog)
        box.add_widget(btn)
        self.root_box.add_widget(box)

    def finish_prolog(self, *args):
        self.prolog_done = True
        self.sync_save()
        self.show_menu(0)

    def show_menu(self, earned=0):
        self.cash += earned
        self.sync_save()
        self.setup_bg()

        box = BoxLayout(orientation="vertical", padding=14, spacing=8)
        top_bar = BoxLayout(spacing=8, size_hint=(1, 0.09))
        top_bar.add_widget(Label(text=f"{self.tr('title')}\n{self.tr('bal')}: ${self.cash}", halign="left", font_size="15sp", bold=True, color=(0.2, 0.95, 0.5, 1), size_hint=(0.68, 1)))
        set_btn = Button(text=self.tr("settings"), font_size="13sp", bold=True, size_hint=(0.32, 1), background_color=(0.3, 0.35, 0.5, 0.9))
        set_btn.bind(on_press=lambda x: self.show_settings())
        top_bar.add_widget(set_btn)
        box.add_widget(top_bar)

        self.preview = CarPreview(size_hint=(1, 0.27))
        self.preview.set_car(CARS[self.car_idx])
        box.add_widget(self.preview)

        self.car_lbl = Label(halign="center", font_size="13sp", size_hint=(1, 0.10))
        box.add_widget(self.car_lbl)

        nav = BoxLayout(spacing=10, size_hint=(1, 0.075))
        for k, d in [("prev", -1), ("next", 1)]:
            b = Button(text=self.tr(k), bold=True, background_color=(0.15, 0.25, 0.45, 0.9))
            b.bind(on_press=lambda x, step=d: self.switch_car(step))
            nav.add_widget(b)
        box.add_widget(nav)

        self.tune_btn = Button(bold=True, font_size="14sp", size_hint=(1, 0.08))
        self.tune_btn.bind(on_press=lambda x: self.show_tuning() if CARS[self.car_idx]["owned"] else None)
        box.add_widget(self.tune_btn)

        self.map_btn = Button(bold=True, font_size="13sp", size_hint=(1, 0.08))
        self.map_btn.bind(on_press=lambda x: (setattr(self, "map_idx", (self.map_idx + 1) % len(MAPS)), self.refresh_menu()))
        box.add_widget(self.map_btn)

        self.mode_btn = Button(bold=True, font_size="13sp", size_hint=(1, 0.08), background_color=(0.25, 0.15, 0.45, 0.9))
        self.mode_btn.bind(on_press=lambda x: (setattr(self, "mode_idx", (self.mode_idx + 1) % 3), self.refresh_menu()))
        box.add_widget(self.mode_btn)

        self.act_btn = Button(font_size="18sp", bold=True, size_hint=(1, 0.12))
        self.act_btn.bind(on_press=self.main_action)
        box.add_widget(self.act_btn)

        self.refresh_menu()
        self.root_box.add_widget(box)

    def refresh_menu(self):
        c, m = CARS[self.car_idx], MAPS[self.map_idx]
        hp = int(c["speed"] + (c["engine_lvl"] - 1) * 45 + (c.get("chip_lvl", 1) - 1) * 35)
        st = self.tr("garage") if c["owned"] else f"{self.tr('price')}: ${c['price']}"
        self.car_lbl.text = f"{c['name']} ({c['year']}) — {st}\nHP: {hp} | Turbo Lv.{c['engine_lvl']} | Chip Lv.{c.get('chip_lvl', 1)}"

        self.tune_btn.text = self.tr("tune") if c["owned"] else self.tr("tune_lock")
        self.tune_btn.background_color = (0.55, 0.22, 0.75, 0.95) if c["owned"] else (0.25, 0.25, 0.3, 0.7)

        self.map_btn.text = f"{self.tr('map')}: {m['name']} [{self.tr('open')}]" if m["unlocked"] else f"{self.tr('map')}: {m['name']} [{self.tr('lock')} — ${m['cost']}]"
        self.map_btn.background_color = (0.15, 0.35, 0.5, 0.9) if m["unlocked"] else (0.45, 0.15, 0.25, 0.9)

        modes_list = self.tr("modes")
        self.mode_btn.text = f"{self.tr('mode')}: {modes_list[self.mode_idx]}"

        if not c["owned"]:
            self.act_btn.text = f"{self.tr('buy_car')} (${c['price']})"
            self.act_btn.background_color = (0.95, 0.6, 0.1, 0.95) if self.cash >= c["price"] else (0.35, 0.35, 0.4, 0.85)
        elif not m["unlocked"]:
            self.act_btn.text = f"{self.tr('buy_map')} (${m['cost']})"
            self.act_btn.background_color = (0.95, 0.6, 0.1, 0.95) if self.cash >= m["cost"] else (0.35, 0.35, 0.4, 0.85)
        else:
            self.act_btn.text = self.tr("start")
            self.act_btn.background_color = (0.1, 0.8, 0.4, 0.95)
    def show_settings(self):
        self.setup_bg()
        box = BoxLayout(orientation="vertical", padding=20, spacing=12)
        box.add_widget(Label(text=self.tr("settings"), font_size="22sp", bold=True, color=(0.2, 0.9, 1, 1), size_hint=(1, 0.14)))

        lang_btn = Button(text=self.tr("lang_btn"), font_size="16sp", bold=True, size_hint=(1, 0.13), background_color=(0.2, 0.45, 0.75, 0.95))
        lang_btn.bind(on_press=self.cycle_lang)
        box.add_widget(lang_btn)

        snd_txt = self.tr("snd_on") if self.sound_on else self.tr("snd_off")
        snd_btn = Button(text=snd_txt, font_size="16sp", bold=True, size_hint=(1, 0.13), background_color=(0.25, 0.4, 0.65, 0.95))
        snd_btn.bind(on_press=self.toggle_sound)
        box.add_widget(snd_btn)

        rst_btn = Button(text=self.tr("reset"), font_size="15sp", bold=True, size_hint=(1, 0.13), background_color=(0.65, 0.2, 0.2, 0.95))
        rst_btn.bind(on_press=self.do_reset)
        box.add_widget(rst_btn)

        box.add_widget(Label(text="By Dzetsina", font_size="20sp", bold=True, color=(0.95, 0.75, 0.2, 1), size_hint=(1, 0.22)))

        back = Button(text=self.tr("back"), font_size="17sp", bold=True, size_hint=(1, 0.14), background_color=(0.15, 0.75, 0.4, 0.95))
        back.bind(on_press=lambda x: self.show_menu(0))
        box.add_widget(back)
        self.root_box.add_widget(box)

    def cycle_lang(self, *args):
        order = ["RU", "UK", "EN"]
        self.lang = order[(order.index(self.lang) + 1) % 3]
        self.sync_save()
        self.show_settings()

    def toggle_sound(self, *args):
        self.sound_on = not self.sound_on
        bgm = SFX.get("bgm")
        if bgm:
            bgm.play() if self.sound_on else bgm.stop()
        self.show_settings()

    def do_reset(self, *args):
        reset_save()
        self.cash = 1000
        self.prolog_done = False
        for i, c in enumerate(CARS):
            c["owned"] = (i == 0)
            c["engine_lvl"] = c["tire_lvl"] = c["chip_lvl"] = 1
            c["kit_lvl"] = 0
        for i, m in enumerate(MAPS):
            m["unlocked"] = (i == 0)
        self.show_prolog()

    def show_tuning(self):
        self.setup_bg()
        c = CARS[self.car_idx]
        box = BoxLayout(orientation="vertical", padding=14, spacing=7)
        box.add_widget(Label(text=f"{self.tr('tune')} // ${self.cash}", font_size="17sp", bold=True, color=(0.8, 0.4, 1, 1), size_hint=(1, 0.08)))
        prev = CarPreview(size_hint=(1, 0.24))
        prev.set_car(c)
        box.add_widget(prev)

        hp = int(c["speed"] + (c["engine_lvl"] - 1) * 45 + (c.get("chip_lvl", 1) - 1) * 35)
        box.add_widget(Label(text=f"{c['name']} // {hp} HP", font_size="13sp", size_hint=(1, 0.06)))

        btns = [
            (f"TURBO Lv.{c['engine_lvl']}/4 (${c['engine_lvl']*400})" if c['engine_lvl'] < 4 else "TURBO MAX", lambda x: self.tune("engine_lvl", 4, 400)),
            (f"TIRES Lv.{c['tire_lvl']}/4 (${c['tire_lvl']*350})" if c['tire_lvl'] < 4 else "TIRES MAX", lambda x: self.tune("tire_lvl", 4, 350)),
            (f"ECU CHIP Lv.{c.get('chip_lvl',1)}/4 (${c.get('chip_lvl',1)*450})" if c.get('chip_lvl', 1) < 4 else "ECU CHIP MAX", lambda x: self.tune("chip_lvl", 4, 450)),
            (f"BODYKIT Lv.{c['kit_lvl']}/2 (${(c['kit_lvl']+1)*500})" if c['kit_lvl'] < 2 else "BODYKIT MAX", lambda x: self.tune("kit_lvl", 2, 500, True)),
            (f"NEON: {NEON_COLORS[c['neon_idx']]} ($150)", self.next_neon),
            ("PAINT COLOR ($200)", self.next_paint)
        ]
        for txt, fn in btns:
            b = Button(text=txt, font_size="13sp", bold=True, size_hint=(1, 0.075), background_color=(0.35, 0.3, 0.65, 0.9))
            b.bind(on_press=fn)
            box.add_widget(b)

        back = Button(text=self.tr("back"), font_size="15sp", bold=True, size_hint=(1, 0.095), background_color=(0.85, 0.25, 0.25, 0.95))
        back.bind(on_press=lambda x: self.show_menu(0))
        box.add_widget(back)
        self.root_box.add_widget(box)

    def tune(self, key, max_v, base_cost, add_one=False):
        c = CARS[self.car_idx]
        cur = c.get(key, 1)
        cost = (cur + (1 if add_one else 0)) * base_cost
        if cur < max_v and self.cash >= cost:
            self.cash -= cost
            c[key] = cur + 1
            self.sync_save()
            self.show_tuning()

    def next_neon(self, *args):
        c = CARS[self.car_idx]
        if self.cash >= 150:
            self.cash -= 150
            c["neon_idx"] = (c["neon_idx"] + 1) % len(NEON_COLORS)
            self.sync_save()
            self.show_tuning()

    def next_paint(self, *args):
        c = CARS[self.car_idx]
        if self.cash >= 200:
            self.cash -= 200
            p_idx = (c.get("paint_idx", 0) + 1) % len(PAINT_COLORS)
            c["paint_idx"] = p_idx
            c["color"] = PAINT_COLORS[p_idx]
            self.sync_save()
            self.show_tuning()

    def switch_car(self, d):
        self.car_idx = (self.car_idx + d) % len(CARS)
        self.preview.set_car(CARS[self.car_idx])
        self.refresh_menu()

    def main_action(self, *args):
        c, m = CARS[self.car_idx], MAPS[self.map_idx]
        if not c["owned"] and self.cash >= c["price"]:
            self.cash -= c["price"]
            c["owned"] = True
            self.show_menu(0)
        elif c["owned"] and not m["unlocked"] and self.cash >= m["cost"]:
            self.cash -= m["cost"]
            m["unlocked"] = True
            self.show_menu(0)
        elif c["owned"] and m["unlocked"]:
            self.start_race()

    def start_race(self):
        if self.bg:
            self.bg.ev.cancel()
        self.root_box.clear_widgets()
        wheel = SteeringWheel(size_hint=(0.36, 0.20), pos_hint={"x": 0.03, "y": 0.02})
        game = LAStreetRace(CARS[self.car_idx], MAPS[self.map_idx], self.mode_idx, wheel, self.show_menu)
        self.root_box.add_widget(game)
        self.root_box.add_widget(wheel)

        hud = Label(text=f"{self.tr('earned')}: $0 | 0 MPH", font_size="16sp", bold=True, size_hint=(0.72, 0.06), pos_hint={"center_x": 0.58, "top": 0.985}, color=(0.3, 1, 0.5, 1))
        nitro = Button(text=self.tr("nitro"), bold=True, size_hint=(0.28, 0.11), pos_hint={"right": 0.96, "y": 0.04}, background_color=(0.1, 0.7, 1, 0.85))
        nitro.bind(on_press=lambda x: (setattr(game, "nitro", True), play_sfx("nitro")), on_release=lambda x: setattr(game, "nitro", False))
        m_btn = Button(text=self.tr("menu"), bold=True, size_hint=(0.2, 0.055), pos_hint={"x": 0.03, "top": 0.985}, background_color=(0.8, 0.2, 0.2, 0.8))
        m_btn.bind(on_press=lambda x: game.stop_game())
        for w_item in (hud, nitro, m_btn):
            self.root_box.add_widget(w_item)

        def upd_hud(dt):
            if game.game_over:
                hud.text = f"{self.tr('crash')} +${game.cash_earned}"
            else:
                hud.text = f"{self.tr('earned')}: ${game.cash_earned} | {game.cur_mph} MPH"

        Clock.schedule_interval(upd_hud, 0.05)


if __name__ == "__main__":
    LAStreetApp().run()
