*This project has been created as part of the 42 curriculum by iyazykov*

# Fly-in

## Description

This project is an object-oriented multi-drone routing and simulation system built in Python 3.10+ with Pygame. Its goal is to navigate a fleet of drones from a single start zone to an end zone across a network of connected zones in as few simulation turns as possible, while enforcing zone types (`normal`, `blocked`, `restricted`, `priority`), hub/connection capacity limits, conflict avoidance, and custom graph algorithms without external graph libraries.

### Overview

* **Map Parsing & Validation:** Parses input maps (`nb_drones`, `start_hub`, `end_hub`, `hub`, and `connection` entries with optional metadata and `#` comments), validates syntax, coordinates, zone types, and positive capacity constraints, and models entities with Pydantic (`Node`, `Connection`, `Nodes_holder`).
* **Pathfinding & Turn Scheduling:** Implements custom A* search (with a custom `MyHeap`) and Yen's k-shortest paths algorithm from scratch, then builds turn-by-turn drone schedules accounting for movement costs (1 turn for `normal`/`priority`, 2 turns for `restricted`, `blocked` excluded), `max_drones` and `max_link_capacity` limits, waiting, and route switching.
* **Interactive Pygame Visualization:** Provides directory and map selection menus, adaptive layout scaling on window resize, simulation speed controls, and real-time `dt`-driven rendering of zones, connections, and drones.

## Instructions

### Prerequisites

* Python 3.10 or later
* `uv` (recommended) and `make`

### Installation

Install project dependencies in the environment using `uv`:

```bash
make install
```

### Execution & Debugging

Run the simulation application:

```bash
make run
```

Run the application under Python's built-in debugger (pdb):

```bash
make debug
```

### Linting & Cleanup

Check code style (flake8) and static typing (mypy):

```bash
make lint
```

Run strict type checking (mypy --strict) alongside flake8:

```bash
make lint-strict
```

Remove generated caches (__pycache__, .mypy_cache) or clean virtual environment/lock artifacts:

```bash
make clean
make clean_all
```

## Resources

### References & Documentation

* **A\* & Heuristic Search:** Classic explanations and formulations of A\* pathfinding on weighted graphs (e.g., Red Blob Games pathfinding guides and standard graph algorithms literature).
* **Yen's $k$-Shortest Paths Algorithm:** Literature and algorithm references on finding loopless $k$-shortest candidate paths between a source and target node.
* **Python & Static Typing:** Official Python documentation (`typing`, `math`, `pdb`), [mypy documentation](https://mypy.readthedocs.io/), and [flake8 documentation](https://flake8.pycqa.org/).
* **Pygame & Data Validation:** Official [Pygame documentation](https://www.pygame.org/docs/) for window management, `Surface`/`Vector2` rendering, and frame timing (`dt`), and [Pydantic documentation](https://docs.pydantic.dev/) for schema and model validation.

### AI Usage

AI was used as a development assistant to speed up routine checks, type narrowing, and documentation drafting, while all logic and design choices were reviewed and verified manually:

* **Static Type Checking (`mypy`) & Refactoring:** Assisted with resolving type-narrowing issues, `None` checks, and union attribute/assignment errors across `src/game_center.py`, `src/logic/solver.py`, and `src/visual/animation_scene.py`, as well as refining `Makefile` targets and cleanup rules.
* **Scheduling & Edge-Case Review:** Helped review scheduling logic in `src/logic/schedule_drones.py` (such as `RESTRICTED` zone handling, capacity checks, and alternative route switching) and window resize handling.
* **Documentation (`README.md`):** Used to structure and draft sections of `README.md` (`Description`, `Instructions`, and `Resources`) aligned with the project implementation and subject requirements.

## Usage Examples

### Map File Format

Maps define the drone count, start/end hubs, intermediate hubs with optional metadata (`zone`, `color`, `max_drones`), bidirectional connections with optional `max_link_capacity`, and `#` comments:

```text
nb_drones: 4
start_hub: start 0 0 [color=green]
end_hub: goal 6 0 [color=red]
hub: a 2 1 [zone=normal max_drones=1]
hub: b 2 -1 [zone=restricted color=yellow]
hub: c 4 0 [zone=priority max_drones=2]
connection: start-a
connection: start-b
connection: a-c
connection: b-c [max_link_capacity=2]
connection: c-goal
# Optional comment line
```

### Interactive Workflow in Pygame

1. Launch the application with make run (or uv run python main.py).

2. Select a map directory in the directory menu (MenuDirectori), then choose a .txt map file in the map menu (MenuTXT).

3. Watch the animated simulation in Animation as drones move along paths computed by A* and Yen's algorithm while respecting zone costs and capacities.

4. During simulation:

    * Resize the window at any time (pygame.RESIZABLE) to recalculate node positions and sprite scaling dynamically.

    * Press Up / Down to adjust drone movement speed.

    * Press Esc (or finish the run) to return to the map selection menu.

### Turn-by-Turn Output Format
533
Each turn lists active drone movements as D<ID>-<zone> (or D<ID>-<connection> while mid-transit toward a restricted zone), omitting stationary drones and stopping once all drones reach the end zone:

```text
D1-a D2-b
D1-c D2-b-c D3-a
D1-goal D2-c D3-c
D2-goal D3-goal
```

## Algorithm Choices & Implementation Strategy

### Why A\* with a Custom Heap and Yen's Algorithm

Because external graph libraries are prohibited, pathfinding is built from scratch using **A\*** backed by a custom min-heap (`MyHeap`) to find low-cost routes from `start_hub` to `end_hub`, paired with **Yen's k-shortest paths** (`yen_algoritm`) to generate multiple candidate paths across the network. A\* combines zone movement costs (`0.5` for `priority`, `1.0` for `normal`, `2.0` for `restricted`, and `inf` for `blocked`) with Euclidean distance to the goal as a heuristic, guiding search toward `end_hub` while filtering out impassable zones. Generating multiple candidate routes via Yen's algorithm gives multi-drone scheduling alternative paths when primary routes become congested or constrained by capacity limits.

### Turn-by-Turn Scheduling & Constraint Handling

Once candidate routes are scored and sorted, `Schedule_drones` builds discrete turn-by-turn schedules (`make_schedule`) for each drone while enforcing occupancy and movement rules:

* **Zone & Connection Capacities:** Checks occupancy per turn against `max_drones` on hubs and `max_link_capacity` on connections, treating `start` and `end` hubs without capacity bottlenecks.
* **Restricted Zones (2-Turn Transit):** Accounts for the extra turn required to enter a `restricted` hub, reserving both the connection step and the destination hub step in sequence without leaving a drone stranded mid-connection.
* **Waiting & Rerouting:** When a move on the current route is blocked at step `t`, the scheduler evaluates alternative candidate routes within a bounded cost delta (`try_change_way`) or holds the drone in place (`wait_in_node`) to avoid deadlocks and capacity violations.

### Modular Architecture & Type Safety

The project separates concerns into distinct object-oriented modules—parsing and Pydantic models (`Node`, `Connection`, `Nodes_holder`), pathfinding (`Solver`), turn scheduling (`Schedule_drones`), orchestration (`GameCenter`), and Pygame rendering (`Animation` and menus). Strict static typing (`mypy --strict`) and `flake8` checks are enforced across modules so `None` states, union types, and dynamic window resizing remain predictable at runtime.

## Visual Representation

The Pygame graphical interface provides real-time visual feedback of the zone network, capacity constraints, and multi-drone movement so users and peers can intuitively follow how paths and turn schedules behave across different maps:

* **Zone & Hub Differentiation:** Renders distinct sprites for `start`, `end`, `normal`, `priority`, `restricted`, and `blocked` hubs alongside hub labels (including multi-color rainbow labels), making zone roles and costs immediately recognizable on the map.
* **Network Topology & Traffic Visibility:** Draws connections between hubs so path forks, bottlenecks, and alternative routes are clear at a glance, while animating drones smoothly using delta time (`dt`) so concurrent moves, waiting, and transit across restricted zones are easy to trace.
* **Adaptive Layout & Interactive Controls:** Dynamically recalculates node coordinates, sprite sizes, and font scaling when resizing the window, while `MenuDirectori` and `MenuTXT` allow quick map browsing, `Up`/`Down` keys adjust simulation speed to inspect dense turns or fast runs, and `Esc` returns cleanly to menu navigation.