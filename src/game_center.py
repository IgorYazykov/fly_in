import pygame
from typing import Any
from .visual import MenuDirectori, MenuTXT, Animation, Animate_drones
from .scraper import Parser
from .aditions import Nodes_holder, Connection, MenuGeneral, Print_Logs
from .logic import Schedule_drones, Solver


class GameCenter():
    def __init__(self) -> None:
        self.width = 1280
        self.height = 700
        self.scenes: dict[str, Any] = {
            "menu_dir": MenuDirectori,
            "menu_txt": MenuTXT,
            "animation": Animation
        }
        self.parser = Parser()
        self.current_scene: MenuDirectori | MenuTXT | Animation = self.scenes[
            "menu_dir"]()
        self.screen = pygame.display.set_mode(
            (self.width, self.height), pygame.RESIZABLE)
        self.cur_dir: Any = None
        self.solver: Solver | None = None
        self.ways: list[tuple[list[Connection], float]] = []
        self.schedule_handeler: Schedule_drones | None = None
        self.drone_handeler: Animate_drones | None = None
        self.draw_drones: bool = False
        self.step: int = 1
        self.anim_of_drones_to_be: bool = False
        self.log_handeler: Print_Logs = Print_Logs()

    def chenge_of_window(self, x: int, y: int) -> None:
        self.width = x
        self.height = y
        if isinstance(self.current_scene, MenuGeneral):
            self.current_scene.update_metric(self.width, self.height)
        elif isinstance(self.current_scene, Animation):
            self.current_scene.update_metric(self.width, self.height)
            if self.draw_drones and self.drone_handeler is not None:
                self.drone_handeler.update_metric_for_all_drones(
                    self.width, self.height)

    def change_scene(self, target_scene: str, data: Any = None) -> None:
        if data is None:
            self.current_scene = self.scenes[target_scene]()
        elif isinstance(data, Nodes_holder):
            self.current_scene = self.scenes[target_scene](data)
        else:
            self.current_scene = self.scenes[target_scene](data)

    def drawing_handeler(self, surface: pygame.Surface) -> None:
        if isinstance(self.current_scene, MenuGeneral):
            self.current_scene.draw_menu(surface)
        if isinstance(self.current_scene, Animation):
            self.current_scene.draw_menu(surface)
            if self.draw_drones and self.drone_handeler is not None:
                self.drone_handeler.draw_drones(surface)

    def go_back_to_txt_menu(self) -> None:
        self.draw_drones = False
        self.step = 1
        self.change_scene('menu_txt', self.cur_dir)
        if isinstance(self.current_scene, MenuGeneral):
            self.current_scene.take_data()
            self.current_scene.update_metric(self.width, self.height)

    def draw_everything(self, node_map: Nodes_holder, dt: float) -> None:
        self.schedule_handeler = Schedule_drones(self.ways,
                                                 node_map.nb_drones,
                                                 node_map.start,
                                                 node_map.end)
        self.schedule_handeler.make_schedule()
        schedule = self.schedule_handeler.take_schedule()
        if self.anim_of_drones_to_be:
            self.drone_handeler = Animate_drones(schedule,
                                                 node_map.nb_drones,
                                                 node_map.start,
                                                 node_map.end)
            self.drone_handeler.find_final_step()
            res_init = self.drone_handeler.drones_handeler(self.width,
                                                           self.height,
                                                           self.step,
                                                           dt)
            if res_init != -1:
                self.draw_drones = True
            else:
                self.go_back_to_txt_menu()
        else:
            self.log_handeler.print_all_logs(schedule)

    def lets_start(self, dt: float) -> None:
        node_map = self.parser.get_map()
        self.anim_of_drones_to_be = self.parser.let_there_be_anim()
        self.change_scene('animation', node_map)
        if isinstance(self.current_scene, Animation):
            all_nodes = self.current_scene.init_all()
        else:
            self.go_back_to_txt_menu()
        if (all_nodes == 1 or not isinstance(all_nodes, list)):
            self.go_back_to_txt_menu()
        else:
            self.current_scene.update_metric(self.width,
                                             self.height)
            self.solver = Solver(all_nodes,
                                 node_map.connections,
                                 node_map.nb_drones,
                                 node_map.start,
                                 node_map.end)

            self.ways = self.solver.yen_algoritm()

            if not self.ways:
                self.go_back_to_txt_menu()
            else:
                self.draw_everything(node_map, dt)

    def game_click_handeler(self, mouse_pos: tuple[int, int], dt: Any) -> None:
        if isinstance(self.current_scene, MenuDirectori):
            self.cur_dir = self.current_scene.handle_click(mouse_pos)
            if self.cur_dir is not None:
                self.go_back_to_txt_menu()
        elif isinstance(self.current_scene, MenuTXT):
            res = self.current_scene.handle_click(mouse_pos)
            if res == "Back":
                self.change_scene('menu_dir')
                self.current_scene.take_data()
                self.current_scene.update_metric(self.width, self.height)
            elif res is not None:
                if self.parser.file_checker(res) == 1:
                    pass
                else:
                    self.lets_start(dt)

    def main_loop(self) -> None:
        pygame.init()
        clock = pygame.time.Clock()
        running = True
        if isinstance(self.current_scene, MenuGeneral):
            self.current_scene.take_data()
            self.current_scene.update_metric(self.width, self.height)

        while running:
            dt = clock.tick(60) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.WINDOWRESIZED:
                    min_w, min_h = 900, 600
                    new_w = max(min_w, event.x)
                    new_h = max(min_h, event.y)
                    if (new_w, new_h) != (event.x, event.y):
                        self.screen = pygame.display.set_mode(
                            (new_w, new_h), pygame.RESIZABLE)
                    self.chenge_of_window(new_w, new_h)
                    # self.chenge_of_window(event.x, event.y)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.game_click_handeler(event.pos, dt)
                    if (isinstance(self.current_scene, MenuTXT)
                       and event.button == 4):
                        self.current_scene.handle_scroll_up()
                    if (isinstance(self.current_scene, MenuTXT)
                       and event.button == 5):
                        self.current_scene.handle_scroll_down()
                elif event.type == pygame.KEYDOWN:
                    if (event.key == pygame.K_ESCAPE
                       and isinstance(self.current_scene, Animation)):
                        self.go_back_to_txt_menu()
                    if (event.key == pygame.K_UP and self.draw_drones
                       and self.drone_handeler is not None):
                        self.drone_handeler.add_speed_for_drones()
                    if (event.key == pygame.K_DOWN and self.draw_drones
                       and self.drone_handeler is not None):
                        self.drone_handeler.subtract_speed_for_drones()
            if self.draw_drones and self.drone_handeler is not None:
                cur_res = self.drone_handeler.drones_handeler(
                    self.width, self.height, self.step, dt)
                if cur_res == -1:
                    self.go_back_to_txt_menu()
                else:
                    self.step += cur_res
            self.screen.fill((30, 30, 30))
            self.drawing_handeler(self.screen)
            pygame.display.flip()
        pygame.quit()
