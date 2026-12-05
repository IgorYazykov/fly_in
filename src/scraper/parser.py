from pydantic import BaseModel, Field, ConfigDict
from typing import Any
from ..aditions import Node, Connection, Nodes_holder
from .validator import Validator


class Parser(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    validator: Validator = Field(default_factory=Validator)
    target_files: list[Any] = Field(default_factory=list)
    files_with_maps: list[Any] = Field(default_factory=list)
    names_levels: list[str] = Field(default_factory=list)
    tmp_map: Nodes_holder = Field(default_factory=Nodes_holder)

    def check_hubs(self,
                   line: str,
                   type_hub: str,
                   sequence_area: bool,
                   file: Any,
                   nb_line: int) -> int:
        if sequence_area:
            print(f'Wrong sequence! "{line}" '
                  '- inside of connection area'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)

        new_node = Node()
        parts = line.split(":", maxsplit=1)
        if not parts[1]:
            print(f'Line "{line}" is incorrect!'
                  f'\nOn the line - {nb_line}'
                  f'\nIn file "{file}"')
            return (1)
        parts_of_atr = parts[1].strip().split(" ", maxsplit=3)

        if (len(parts_of_atr) > 4 or len(parts_of_atr) < 3):
            print(f'Wrong amount of argument in line: "{line}"'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)
        if "-" in parts_of_atr[0]:
            print(f'Character "-" detectet in name: "{line}"'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)
        if any(parts_of_atr[0]
               in name for name in [self.tmp_map.start.name,
                                    *(node.name
                                      for node
                                      in self.tmp_map.nodes),
                                    self.tmp_map.end.name]):
            print(f'Duplikat of name - "{parts_of_atr[0]}"'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)

        new_node.name = parts_of_atr[0]

        if (self.validator.coord_take(parts_of_atr[1],
                                      'x',
                                      new_node,
                                      file,
                                      nb_line) == 1
            or self.validator.coord_take(parts_of_atr[2],
                                         'y',
                                         new_node,
                                         file,
                                         nb_line) == 1):
            return (1)

        if self.validator.check_dub_of_coord(new_node,
                                             self.tmp_map) == 1:
            print('Duplikat of coordinates detected'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)

        if len(parts_of_atr) > 3:
            if (parts_of_atr[3].count("[") - parts_of_atr[3].count("]") != 0):
                print(f'Incorrect metadata - "{parts_of_atr[3]}"'
                      f'\nOn the line - {nb_line}'
                      f'\nIn the file "{file}"\n')
                return (1)
            list_metadata = parts_of_atr[3].strip("[]").split(" ")
            if len(list_metadata) > 3:
                print(f'Incorrect metadata - "{list_metadata}"'
                      f'\nOn the line - {nb_line}'
                      f'\nIn the file "{file}"\n')
                return (1)
            if self.validator.metadata_cheker(list_metadata,
                                              new_node,
                                              type_hub,
                                              file,
                                              nb_line) == 1:
                return (1)

        if type_hub == 'start_hub':
            new_node.max_drones = self.tmp_map.nb_drones
            self.tmp_map.start = new_node
        if type_hub == 'hub':
            self.tmp_map.nodes.append(new_node)
        if type_hub == 'end_hub':
            new_node.max_drones = self.tmp_map.nb_drones
            self.tmp_map.end = new_node
        return (0)

    def conection_checker(self, file: Any, line: str, nb_line: int) -> int:
        parts = line.split(":", maxsplit=1)
        parts_of_data = parts[1].strip().split(" ")
        if len(parts_of_data) > 2:
            print(f'Incorrect metadata in line: "{line}"'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)
        if len(parts_of_data) == 1 and not parts_of_data[0]:
            print(f'Field of conection is empty: "{line}"'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)
        if "-" not in parts_of_data[0]:
            print(f'Incorrect connections! The line: "{line}"'
                  ' hasn`t separator "-"'
                  f'\nOn the line - {nb_line}'
                  f'\nIn the file "{file}"\n')
            return (1)

        connection = Connection()
        names = parts_of_data[0].split("-")
        if self.validator.check_name_connections(file,
                                                 self.tmp_map,
                                                 connection,
                                                 names,
                                                 nb_line) == 1:
            return (1)
        if len(parts_of_data) > 1:
            meta_data = parts_of_data[1].strip("[]").split("=")
            if len(meta_data) != 2:
                print(f'Incorect metadata - "{parts_of_data[1]}"'
                      f'\nOn the line - {nb_line}'
                      f'\nIn the file "{file}"\n')
                return (1)
            if self.validator.check_meta_for_con(file,
                                                 connection,
                                                 meta_data,
                                                 nb_line) == 1:
                return (1)
        self.tmp_map.connections.append(connection)
        return (0)

    def file_checker(self, file: Any) -> int:
        with open(file) as f:
            data = f.read()
            if not data:
                print(f'"{file}" is empty!\n')
                return (1)

            text: list[str] = []
            for raw_line in data.splitlines():
                line_s = raw_line.strip()
                if "#" in line_s:
                    if line_s.index("#") == 0:
                        continue
                    else:
                        line_s = line_s.split('#', maxsplit=1)[0]
                if not line_s:
                    continue
                text.append(line_s)

            if self.validator.check_all_lines(text, file) == 1:
                return (1)

            self.tmp_map = Nodes_holder()
            self.tmp_map.name = str(file.name)
            sequence_area = False
            for line in range(len(text)):
                if line == 0:
                    if text[line].startswith('nb_drones:'):
                        text_elem = text[line].split(":", maxsplit=1)
                        try:
                            self.tmp_map.nb_drones = int(text_elem[1].strip())
                        except Exception:
                            print(f'Number of drons must be '
                                  'integer and more then 0!'
                                  f'\nOn the line - {line + 1}'
                                  f'\nIn file "{file}"\n')
                            return (1)
                    else:
                        print(f'"{file}" has not "nb_drones" on first line!'
                              f'\nOn the line - {line + 1}')
                        return (1)
                elif text[line].startswith('start_hub:'):
                    if self.check_hubs(
                       text[line],
                       'start_hub',
                       sequence_area,
                       file,
                       (line + 1)) == 1:
                        return (1)
                elif text[line].startswith('end_hub:'):
                    if self.check_hubs(
                       text[line],
                       'end_hub',
                       sequence_area,
                       file,
                       (line + 1)) == 1:
                        return (1)
                elif text[line].startswith('hub:'):
                    if self.check_hubs(
                       text[line],
                       'hub',
                       sequence_area,
                       file,
                       (line + 1)) == 1:
                        return (1)

                elif text[line].startswith('connection:'):
                    if not sequence_area:
                        sequence_area = True
                    if self.conection_checker(file,
                                              text[line],
                                              (line + 1)) == 1:
                        return (1)

                else:
                    print(f'Incorect line - {text[line]}'
                          f'\nOn the line - {line + 1}'
                          f'\nIn file "{file}"\n')
                    return (1)

        return (0)

    def get_map(self) -> Nodes_holder:
        return self.tmp_map

    def let_there_be_anim(self) -> bool:
        if self.tmp_map.nb_drones > 1000:
            print("Sorry, but it`s too much!")
            return False
        return True
