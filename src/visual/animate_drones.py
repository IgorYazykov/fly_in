from ..aditions import Connection, Node, Print_Logs
from .drone import Drone
from typing import Any
import pygame


class Animate_drones():
    def __init__(self,
                 schedule: list[list[tuple[Node | Connection, int]]],
                 nb_drones: int,
                 start: Node,
                 end: Node) -> None:
        self.schedule: list[list[tuple[Node | Connection, int]]] = schedule
        self.nb_drones: int = nb_drones
        self.all_drones: list[Drone] = []
        self.start: Node = start
        self.end: Node = end
        self.final_step: int = 0
        self.counter_id: int = 0
        self.cur_speed: int = 100
        self.logs_handeler: Print_Logs = Print_Logs()

    def update_metric_for_all_drones(self, width: int, height: int) -> None:
        for drone in self.all_drones:
            drone.update_metric(width, height)

    def create_new_drone(self) -> int:
        new_drone = Drone(self.counter_id,
                          self.start.center_x,
                          self.start.center_y,
                          self.start,
                          self.cur_speed)
        if new_drone.init_all() == 1:
            return 1
        self.all_drones.append(new_drone)
        self.counter_id += 1
        return 0

    def check_drones(self) -> None:
        if not self.all_drones:
            return
        self.all_drones = [drone
                           for drone in self.all_drones
                           if drone.position != self.end]

    def draw_drones(self, surface: pygame.Surface) -> None:
        for drone in self.all_drones:
            drone.draw(surface)

    def find_final_step(self) -> None:
        for way in self.schedule:
            for item in way:
                if item[1] > self.final_step:
                    self.final_step = item[1]

    def take_targets(self, id: int, step: int) -> Node | Connection | None:
        for target, target_step in self.schedule[id]:
            if target_step == step and isinstance(target, (Node, Connection)):
                return target
        return None

    def take_logs(self, drone: Drone, target: Connection | Node) -> None:
        self.logs_handeler.add_element(drone.id, target)

    def replace_all_targets(self) -> None:
        for drone in self.all_drones:
            drone.raplace_target()

    def drones_handeler(self,
                        width: int,
                        height: int,
                        step: int,
                        dt: Any) -> int:
        for id in range(self.counter_id, self.nb_drones):
            if self.take_targets(id, step) is not None:
                if self.create_new_drone() == 1:
                    return -1
                self.update_metric_for_all_drones(width, height)

        for drone in self.all_drones:
            if not drone.have_target:
                target = self.take_targets(drone.id, step)
                if target is not None:
                    drone.take_target(target)
                    self.take_logs(drone, target)

        counter_drones_in_target = 0
        for drone in self.all_drones:
            if drone.move_to_target(dt):
                counter_drones_in_target += 1

        if (self.all_drones
           and counter_drones_in_target == len(self.all_drones)):
            self.check_drones()
            self.replace_all_targets()
            self.logs_handeler.print_log()
            return 1
        return 0

    def change_speed_for_all(self) -> None:
        if self.all_drones:
            for drone in self.all_drones:
                drone.change_speed(self.cur_speed)

    def add_speed_for_drones(self) -> None:
        self.cur_speed += 10
        self.change_speed_for_all()

    def subtract_speed_for_drones(self) -> None:
        self.cur_speed -= 10
        self.change_speed_for_all()
