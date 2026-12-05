from .structures import Connection, Node


class Print_Logs:
    def __init__(self) -> None:
        self.string_of_step: str = ""
        self.colors: dict[str, str] = {
            "red": "\033[38;5;196m",
            "green": "\033[38;5;46m",
            "blue": "\033[38;5;21m",
            "yellow": "\033[38;5;226m",
            "orange": "\033[38;5;208m",
            "purple": "\033[38;5;129m",
            "pink": "\033[38;5;213m",
            "black": "\033[38;5;16m",
            "white": "\033[38;5;15m",
            "grey": "\033[38;5;244m",
            "brown": "\033[38;5;130m",
            "cyan": "\033[38;5;51m",
            "magenta": "\033[38;5;201m",
            "maroon": "\033[38;5;88m",
            "gold": "\033[38;5;220m",
            "darkred": "\033[38;5;52m",
            "violet": "\033[38;5;135m",
            "crimson": "\033[38;5;161m",
            "lime": "\033[38;5;118m",
        }
        self.rainbow: list[str] = [
            "\033[38;5;196m",
            "\033[38;5;208m",
            "\033[38;5;226m",
            "\033[38;5;46m",
            "\033[38;5;51m",
            "\033[38;5;21m",
            "\033[38;5;129m",
        ]
        self.postfix: str = "\033[0m"
        self.counter: int = 0

    def paint_to_rainbow(self, name: str) -> str:
        nb_color = 0
        colored_name = ""
        for ch in name:
            if nb_color >= 6:
                nb_color = 0
            colored_name += self.rainbow[nb_color] + ch + self.postfix
            nb_color += 1
        return colored_name

    def return_color(self, target_color: str, target_name: str) -> str:
        if target_color != "rainbow":
            prefix = self.colors.get(target_color)
            return f"{prefix}{target_name}{self.postfix}"
        else:
            return self.paint_to_rainbow(target_name)

    def add_element(self, id: int, target: Connection | Node) -> None:
        if isinstance(target, Connection):
            name_1 = self.return_color(target.hub_s.color, target.hub_s.name)
            name_2 = self.return_color(target.hub_e.color, target.hub_e.name)
            self.string_of_step += f"D{id}-{name_1}"
            self.string_of_step += f"-{name_2}"
        else:
            name = self.return_color(target.color, target.name)
            self.string_of_step += f"D{id}-{name}"
        self.string_of_step += " "

    def print_log(self) -> None:
        if not self.string_of_step:
            print(f"Simulation finished on {self.counter} step")
            print("--------------")
        else:
            print(self.string_of_step)
            self.string_of_step = ""
            self.counter += 1

    def print_all_logs(self,
                       schedule: dict[
                           int, list[tuple[Node | Connection, int]]]) -> None:
        for item in schedule.values():
            for target, dron_id in item:
                self.add_element(dron_id, target)
            self.print_log()
