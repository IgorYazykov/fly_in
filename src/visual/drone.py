from ..aditions import Connection, Node
from typing import Any
import pygame


class Drone:
    def __init__(self,
                 id: int,
                 x: int,
                 y: int,
                 position: Node,
                 speed: int) -> None:
        self.id: int = id
        self.x: int = x
        self.y: int = y
        self.center_x: int = 0
        self.center_y: int = 0
        self.position: Node | Connection = position
        self.target: Node | Connection = position
        self.img_drone_or_1: pygame.Surface | None = None
        self.img_drone_or_2: pygame.Surface | None = None
        self.img_drone_list: list[pygame.Surface] | None = None
        self.drone_size: int = 0
        self.in_hub: bool = True
        self.have_target: bool = False
        self.pos_vector: pygame.Vector2 | None = None
        self.target_vector: pygame.Vector2 | None = None
        self.speed: int = speed
        self.current_frame: int = 0

    def init_all(self) -> int:
        try:
            self.img_drone_or_1 = pygame.image.load("src/img/Drone1.png")
            self.img_drone_or_2 = pygame.image.load("src/img/Drone2.png")
        except pygame.error as err:
            print(err)
            return (1)
        except FileNotFoundError as err:
            print(err)
            return (1)
        return 0

    def update_metric(self, width: int, height: int) -> None:
        base_w, base_h = 1280, 720
        scale = min(width / base_w, height / base_h)
        base_drone_size = 150
        self.drone_size = max(8, int(base_drone_size * scale))
        if isinstance(self.position, Connection):
            self.center_x = ((self.position.hub_s.center_x
                              + self.position.hub_e.center_x) // 2)
            self.center_y = ((self.position.hub_s.center_y
                              + self.position.hub_e.center_y) // 2)
        else:
            self.center_x = self.position.center_x
            self.center_y = self.position.center_y
        if self.img_drone_or_1 is not None and self.img_drone_or_2 is not None:
            self.img_drone_list = [pygame.transform.scale(self.img_drone_or_1,
                                                        (self.drone_size,
                                                        self.drone_size)),
                                pygame.transform.scale(self.img_drone_or_2,
                                                        (self.drone_size,
                                                        self.drone_size))]
        if self.pos_vector is None:
            self.pos_vector = pygame.Vector2(float(self.center_x),
                                             float(self.center_y))
        if isinstance(self.target, Connection):
            self.target_vector = pygame.Vector2(
                float((self.target.hub_s.center_x
                       + self.target.hub_e.center_x) / 2),
                float((self.target.hub_s.center_y
                       + self.target.hub_e.center_y) / 2))
        else:
            self.target_vector = pygame.Vector2(float(self.target.center_x),
                                                float(self.target.center_y))

    def chek_in_target(self) -> bool:
        if (self.pos_vector is not None
            and self.target_vector is not None
            and self.pos_vector.distance_to(self.target_vector) <= 10.0):
            return True
        return False

    def raplace_target(self) -> None:
        self.position = self.target
        self.have_target = False

    def move_to_target(self, dt: Any) -> bool:
        if self.pos_vector is None or self.target_vector is None:
            return False
        if self.chek_in_target():
            # self.pos_vector = self.pos_vector.copy()
            return True
        self.pos_vector = self.pos_vector.move_towards(
            self.target_vector, self.speed * dt)
        return False
        

    def take_target(self, target: Node | Connection) -> None:
        self.target = target
        if isinstance(target, Node):
            # print(f"target {target.name} for {self.id}")
            self.target_vector = pygame.Vector2(
                float(target.center_x),
                float(target.center_y))
        elif isinstance(target, Connection):
            self.target_vector = pygame.Vector2(
                float((target.hub_s.center_x
                       + target.hub_e.center_x) / 2),
                float((target.hub_s.center_y
                       + target.hub_e.center_y) / 2))
        self.have_target = True

    def draw(self, surface: pygame.Surface) -> None:
        if self.current_frame >= 1:
            self.current_frame = 0
        else:
            self.current_frame += 1
        half = self.drone_size // 2
        if self.pos_vector is not None:
            draw_pos = (int(self.pos_vector.x - half),
                        int(self.pos_vector.y - half))
        if self.img_drone_list is not None:
            surface.blit(self.img_drone_list[self.current_frame], draw_pos)

    def change_speed(self, new_speed: int) -> None:
        self.speed = new_speed
