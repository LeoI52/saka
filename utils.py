"""
@author : Léo Imbert
@created : 06/02/2026
@updated : 06/02/2026
"""

#? -------------------- IMPORTATIONS -------------------- ?#

import random
import pyxel
import time
import math

#? -------------------- COLORS -------------------- ?#

DEFAULT_PYXEL_COLORS = [0x000000, 0x2B335F, 0x7E2072, 0x19959C, 0x8B4852, 0x395C98, 0xA9C1FF, 0xEEEEEE, 0xD4186C, 0xD38441, 0xE9C35B, 0x70C6A9, 0x7696DE, 0xA3A3A3, 0xFF9798, 0xEDC7B0]
DEFAULT_PICO8_COLORS = [0x000000, 0x1D2B53, 0x7E2553, 0x008751, 0xAB5236, 0x5F574F, 0xC2C3C7, 0xFFF1E8, 0xFF004D, 0xFFA300, 0xFFEC27, 0x00E436, 0x29ADFF, 0x83769C, 0xFF77A8, 0xFFCCAA]

#? -------------------- TRANSITIONS -------------------- ?#

class Transition:

    def __init__(self, new_scene_id:int, speed:int, transition_color:int, new_camera_x:int=0, new_camera_y:int=0, action=None, load_pyxres:bool=False, load_palette:bool=False):
        self.new_scene_id = new_scene_id
        self.speed = speed
        self.transition_color = transition_color
        self.new_camera_x = new_camera_x
        self.new_camera_y = new_camera_y
        self.action = action
        self.load_pyxres = load_pyxres
        self.load_palette = load_palette
        self.direction = 1

#? -------------------- SCENE MANAGER -------------------- ?#

class PyxelManager:

    def __init__(self, width:int, height:int, scenes:list, default_scene_id:int=0, fps:int=60, fullscreen:bool=False, mouse:bool=False, quit_key:int=pyxel.KEY_ESCAPE, camera_x:int=0, camera_y:int=0, debug_background_color:int=0, debug_text_color:int=7):
        
        self.__scenes_dict = {scene.id:scene for scene in scenes}
        self.__current_scene = self.__scenes_dict[default_scene_id]
        self.__current_scene_id = default_scene_id
        self.__transition = None

        self.__cam_x = self.__cam_tx = camera_x
        self.__cam_y = self.__cam_ty = camera_y
        self.__cam_interpolation = 0.1
        self.__cam_bounds = (-float("inf"), -float("inf"), float("inf"), float("inf"))
        self.__shake_amount = 0
        self.__shake_decay = 0

        self.__fps = fps
        self.__previous_frame_time = time.time()
        self.__current_fps = 0

        self.debug = False
        self.debug_background_color = debug_background_color
        self.debug_text_color = debug_text_color

        pyxel.init(width, height, fps=fps, quit_key=quit_key)
        pyxel.fullscreen(fullscreen)
        pyxel.mouse(mouse)

        if self.__current_scene.pyxres_path:
            pyxel.load(self.__current_scene.pyxres_path)
        pyxel.colors.from_list(self.__current_scene.palette)
        pyxel.title(self.__current_scene.title)
        pyxel.screen_mode(self.__current_scene.screen_mode)

    @property
    def camera_x(self)-> int|float:
        return self.__cam_x
    
    @property
    def camera_y(self)-> int|float:
        return self.__cam_y

    @property
    def mouse_x(self)-> int:
        return self.__cam_x + pyxel.mouse_x
    
    @property
    def mouse_y(self)-> int:
        return self.__cam_y + pyxel.mouse_y
    
    @property
    def current_scene_id(self)-> int:
        return self.__current_scene_id

    def set_camera(self, new_camera_x:int, new_camera_y:int):
        self.__cam_x = self.__cam_tx = max(self.__cam_bounds[0], min(new_camera_x, self.__cam_bounds[2] - pyxel.width))
        self.__cam_y = self.__cam_ty = max(self.__cam_bounds[1], min(new_camera_y, self.__cam_bounds[3] - pyxel.height))

    def move_camera(self, new_camera_x:int, new_camera_y:int, interpolation:float=0.1):
        self.__cam_tx = max(self.__cam_bounds[0], min(new_camera_x, self.__cam_bounds[2] - pyxel.width))
        self.__cam_ty = max(self.__cam_bounds[1], min(new_camera_y, self.__cam_bounds[3] - pyxel.height))
        self.__cam_interpolation = interpolation

    def set_camera_bounds(self, min_x:int, min_y:int, max_x:int, max_y:int):
        self.__cam_bounds = (min_x, min_y, max_x, max_y)
        self.__cam_tx = max(self.__cam_bounds[0], min(self.__cam_tx, self.__cam_bounds[2] - pyxel.width))
        self.__cam_ty = max(self.__cam_bounds[1], min(self.__cam_ty, self.__cam_bounds[3] - pyxel.height))
        self.__cam_x = max(self.__cam_bounds[0], min(self.__cam_x, self.__cam_bounds[2] - pyxel.width))
        self.__cam_y = max(self.__cam_bounds[1], min(self.__cam_y, self.__cam_bounds[3] - pyxel.height))

    def shake_camera(self, amount:int, decay:float):
        self.__shake_amount = amount
        self.__shake_decay = decay

    def change_scene(self, new_scene_id:int, new_camera_x:int=0, new_camera_y:int=0, action=None, load_pyxres:bool=False, load_palette:bool=False):
        self.set_camera(new_camera_x, new_camera_y)

        self.__current_scene = self.__scenes_dict[new_scene_id]
        self.__current_scene_id = new_scene_id
        if action:
            action()

        if self.__current_scene.pyxres_path and load_pyxres:
            pyxel.load(self.__current_scene.pyxres_path)
        if load_palette:
            pyxel.colors.from_list(self.__current_scene.palette)
        pyxel.title(self.__current_scene.title)
        pyxel.screen_mode(self.__current_scene.screen_mode)

    def change_scene_transition(self, transition:Transition):
        self.__transition = transition

    def finish_transition(self):
        self.__transition = None

    def apply_palette_effect(self, effect_function, **kwargs):
        pyxel.colors.from_list(effect_function(self.__current_scene.palette, kwargs))

    def reset_palette(self):
        pyxel.colors.from_list(self.__current_scene.palette)

    def update(self):
        if self.__transition:
            self.__transition.update(self)

        self.__cam_x += (self.__cam_tx - self.__cam_x) * self.__cam_interpolation
        self.__cam_y += (self.__cam_ty - self.__cam_y) * self.__cam_interpolation

        if self.__shake_amount > 0:
            a = self.__shake_amount
            pyxel.camera(self.__cam_x + random.uniform(-a, a), self.__cam_y + random.uniform(-a, a))
            self.__shake_amount = max(0, self.__shake_amount - self.__shake_decay)
        else:
            pyxel.camera(self.__cam_x, self.__cam_y)

        if not self.__transition:
            self.__current_scene.update()

    def draw(self):
        self.__current_scene.draw()
        if self.__transition:
            self.__transition.draw(self)

        if self.debug:
            pyxel.rect(self.__cam_x + 1, self.__cam_y + 1, 66, 27, self.debug_background_color)
            pyxel.text(self.__cam_x + 3, self.__cam_y + 3, f"Scene[{self.__current_scene.id}]", self.debug_text_color)
            pyxel.text(self.__cam_x + 3, self.__cam_y + 9, f"Screen[{pyxel.mouse_x},{pyxel.mouse_y}]", self.debug_text_color)
            pyxel.text(self.__cam_x + 3, self.__cam_y + 15, f"World[{self.mouse_x:.0f},{self.mouse_y:.0f}]", self.debug_text_color)
            pyxel.text(self.__cam_x + 3, self.__cam_y + 21, f"Fps[{self.__current_fps:.0f}]", self.debug_text_color)

        if pyxel.frame_count % self.__fps == 0:
            self.__current_fps = 1 / (time.time() - self.__previous_frame_time)
        self.__previous_frame_time = time.time()

    def run(self):
        pyxel.run(self.update, self.draw)

class Scene:

    def __init__(self, id:int, title:str, update, draw, pyxres_path:str=None, palette:list=DEFAULT_PYXEL_COLORS, screen_mode:int=0):
        self.id = id
        self.title = title
        self.update = update
        self.draw = draw
        self.pyxres_path = pyxres_path
        self.palette = palette
        self.screen_mode = screen_mode

#? -------------------- PARTICLES -------------------- ?#

class Particle:

    def __init__(self, x:int, y:int, lifespan:int, speed:int, target:tuple, friction:tuple=(0, 0), acceleration:tuple=(0, 0), dither_duration:int=0, zorder:int=0):
        self.x, self.y = x, y
        self.lifespan = lifespan
        self.fx, self.fy = friction
        self.ax, self.ay = acceleration
        self.dither = 1
        self.dither_duration = max(dither_duration, 0)
        self.zorder = zorder

        dx = target[0] - x
        dy = target[1] - y
        mag = (dx ** 2 + dy ** 2) ** 0.5
        self.vx = dx / mag * speed if mag != 0 else 0
        self.vy = dy / mag * speed if mag != 0 else 0

    def update(self):
        self.lifespan -= 1

        self.vx += self.fx + self.ax
        self.vy += self.fy + self.ay
        self.x += self.vx
        self.y += self.vy

        if self.lifespan <= self.dither_duration and self.dither_duration:
            self.dither -= 1 / self.dither_duration

class ShapeParticle(Particle):

    def __init__(self, x:int, y:int, w:int, h:int, colors:int|list, lifespan:int, speed:int, target:tuple, friction:tuple=(0, 0), acceleration:tuple=(0, 0), grow:tuple=(0, 0), dither_duration:int=0, hollow:bool=False, zorder:int=0):
        super().__init__(x, y, lifespan, speed, target, friction, acceleration, dither_duration, zorder)
        self.w, self.h = w, h
        self.colors = [colors] if isinstance(colors, int) else colors
        self.colors_length = len(self.colors)
        self.current_color = 0
        self.lifespan = round(lifespan / self.colors_length) * self.colors_length
        self.initial_lifespan = self.lifespan
        self.gw, self.gh = grow
        self.hollow = hollow

    def update(self):
        super().update()

        self.w += self.gw
        self.h += self.gh

        if self.w < 1 or self.h < 1:
            self.lifespan = 0

        if self.lifespan > 0 and self.lifespan % (self.initial_lifespan / self.colors_length) == 0:
            self.current_color = (self.current_color + 1) % self.colors_length

class LineParticle(ShapeParticle):

    def __init__(self, x:int, y:int, lenght:int, colors:int|list, lifespan:int, speed:int, target:tuple, friction:tuple=(0, 0), acceleration:tuple=(0, 0), grow:int=0, dither_duration:int=0, zorder:int=0):
        super().__init__(x, y, 1, 1, colors, lifespan, speed, target, friction, acceleration, (1, 1), dither_duration, False, zorder)
        self.grow = grow
        self.lenght = lenght

    def update(self):
        super().update()

        self.lenght += self.grow

    def draw(self):
        vx2 = self.vx + self.fx + self.ax
        vy2 = self.vy + self.fy + self.ay
        mag = (vx2 ** 2 + vy2 ** 2) ** 0.5
        x2 = self.x + (vx2 / mag * self.lenght) if mag != 0 else self.x
        y2 = self.y + (vy2 / mag * self.lenght) if mag != 0 else self.y

        pyxel.dither(self.dither)
        pyxel.line(self.x, self.y, x2, y2, self.colors[self.current_color])
        pyxel.dither(1)

class ParticleManager:

    def __init__(self):
        self.particles = []

    def reset(self):
        self.particles = []

    def add_particle(self, new_particle):
        self.particles.append(new_particle)

    def spawn(self, particle_type, amount:int, x:int, y:int, tx:tuple=(-3, 3), ty:tuple=(-3, 3), **kwargs):
        for _ in range(amount):
            params = {"x":x, "y":y, "target":(vrange(tx), vrange(ty))}
            params.update({key: vrange(val) for key, val in kwargs.items()})
            self.add_particle(particle_type(**params))

    def burst(self, particle_type, x:int, y:int, amount:int=20, radius:int=40, speed:tuple=(1,4), **kwargs):
        for _ in range(amount):
            angle = random.uniform(0, 360)
            tx = x + math.cos(math.radians(angle)) * radius
            ty = y + math.sin(math.radians(angle)) * radius

            params = {"x":x, "y":y, "target":(tx, ty), "speed":vrange(speed)}
            params.update({key: vrange(val) for key, val in kwargs.items()})
            self.add_particle(particle_type(**params))

    def update(self):
        for particle in self.particles:
            particle.update()

        self.particles = [particle for particle in self.particles if particle.lifespan]
        self.particles = sorted(self.particles, key=lambda particle: particle.zorder)

    def draw(self):
        for particle in self.particles:
            particle.draw()

def vrange(value):
    if not isinstance(value, (tuple, list)):
        return value
    if isinstance(value[0], (tuple, list)):
        return tuple(vrange(v) for v in value)

    a, b = value
    if isinstance(a, int) and isinstance(b, int):
        return random.randint(a, b)
    return random.uniform(a, b)

#? -------------------- BACKGROUNDS -------------------- ?#

class MatrixRainBackground:
    
    def __init__(self, columns:int=32, speed:float=1.5, colors:list=[3, 11, 7]):
        self.column_width = pyxel.width // columns
        self.columns = columns
        self.speed = speed
        self.colors = colors
        self.drops = [[random.randint(-20, pyxel.height), random.uniform(0.5, 2.0), random.randint(5, 20)] for _ in range(columns)]
    
    def update(self):
        for drop in self.drops:
            drop[0] += drop[1] * self.speed
            if drop[0] > pyxel.height + drop[2]:
                drop[0] = -drop[2]
                drop[1] = random.uniform(0.5, 2.0)
                drop[2] = random.randint(5, 20)
    
    def draw(self, camera_x:int=0, camera_y:int=0):
        for i, (y, speed, length) in enumerate(self.drops):
            x = i * self.column_width + self.column_width // 2
            for j in range(length):
                char_y = y - j * 4
                if 0 <= char_y < pyxel.height:
                    color_idx = min(j // 3, len(self.colors) - 1)
                    pyxel.rect(camera_x + x, camera_y + char_y, 2, 3, self.colors[color_idx])

#? -------------------- COLLISIONS -------------------- ?#

def collision_rect_rect(x1:int, y1:int, w1:int, h1:int, x2:int, y2:int, w2:int, h2:int)-> bool:
    return not (x1 + w1 < x2 or x2 + w2 < x1 or y1 + h1 < y2 or y2 + h2 < y1)

#? -------------------- OTHER -------------------- ?#

def clamp(value:float, min_value:float, max_value:float)-> float:
    return max(min_value, min(max_value, value))
