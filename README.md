# KTANE_App
# KTANE CLI Toolkit

A Python command-line companion for *Keep Talking and Nobody Explodes* (KTANE). The toolkit translates the game's module rules into interactive prompts, lookup tables, and algorithms to help the expert player interpret information and provide instructions to the defuser.

The application maintains session-specific game information, offers a countdown and strike tracker, and provides a central terminal interface for solving or referencing eleven standard game modules.

> This is an unofficial companion for the video game only. It does not interact with real-world explosive devices.

## Features

- Interactive game-session setup with serial number, battery count, port, and indicator information.
- Eleven module commands, including rule-based solvers and reference tools.
- Color-coded solutions, warnings, and errors.
- Countdown timer and manually updated strike tracking.
- Tab completion for module and session commands.
- Reusable session information and a reset command for starting another round.
- Packaged Windows executable and PyInstaller build configuration.
- Experimental Tkinter interfaces for future GUI development.

## Supported modules

| Command | Game module | Functionality |
| --- | --- | --- |
| `wires` | Wires | Rule-based wire selection |
| `button` | The Button | Press, hold, and release guidance |
| `simon` | Simon Says | Color lookup using serial and strike information |
| `who` | Who's on First | Display-position and word-priority lookup |
| `memory` | Memory | Tracks previous stages and button selections |
| `keypad` | Keypads | Opens a visual reference |
| `maze` | Mazes | Identifies a maze and computes a shortest path |
| `morse` | Morse Code | Decodes input or matches partial words to frequencies |
| `complicated` | Complicated Wires | Evaluates wire properties and session information |
| `sequences` | Wire Sequences | Tracks wire-color occurrences across panels |
| `passwords` | Passwords | Filters possible words by available letters |

## Technologies

| Technology | Purpose |
| --- | --- |
| Python 3 | Core application and module logic |
| Colorama | Colored terminal output |
| readline | Command history/editing and tab completion |
| threading | Background countdown updates |
| Dijkstra's algorithm | Shortest-path maze solving |
| Tkinter | Experimental graphical interfaces |
| PyInstaller | Standalone executable packaging |

## Getting started

### Option 1: Windows executable

The repository includes a prebuilt executable:

[`dist/KTANE_CLI_Toolkit.exe`](dist/KTANE_CLI_Toolkit.exe)

Download or extract the repository, then launch the executable. As with any downloaded executable, run it only if you trust its source. Its current behavior has not been independently verified against the Python source.

### Option 2: Run from source

Open a terminal in the repository root.

Install the external dependencies:

```bash
python -m pip install colorama
```

On Windows, install the `readline` compatibility package as well:

```bash
python -m pip install pyreadline3
```

Python distributions on macOS and Linux typically provide `readline` already. Use a terminal that supports ANSI escape sequences and, preferably, UTF-8 output.

Launch the main application:

```bash
python ktane_test.py
```

Type `start` and follow the game-session setup prompts. The countdown begins when you enter the timer duration, so have the relevant in-game information ready.

### Session commands

| Command | Description |
| --- | --- |
| `help` | List the available commands |
| `info` | Display stored game-session information |
| `status` | Display the timer and strike status |
| `timer start` | Start the default five-minute countdown |
| `timer start 10` | Start a ten-minute countdown |
| `timer stop` | Stop timer updates |
| `strike` | Record a strike manually |
| `reset` | Reset session state and configure a new game |
| `exit` | Close the application |

Enter a module command to launch its interactive prompts. Most module prompts accept `q` to return to the main menu.

## Application design

```mermaid
flowchart TD
    A[Terminal interface] --> B[Session setup]
    B --> C[Stored session information]
    B --> D[Countdown and strike tracker]
    C --> E[Command dispatcher]
    E --> F[Rule-based module solvers]
    E --> G[Reference images]
    E --> H[Maze pathfinding]
    F --> I[Formatted terminal output]
    H --> I
```

The application separates individual module functions from shared input helpers and game-session data. The maze component uses predefined grid layouts, indicator coordinates, and Dijkstra's algorithm to determine a shortest route.

## Build the executable

The included PyInstaller specification packages the main CLI script, reference assets, and application icon.

```bash
python -m pip install pyinstaller
python -m PyInstaller KTANE_CLI_Toolkit.spec
```

Run these commands from the repository root. On Windows, the output should be created in `dist/KTANE_CLI_Toolkit.exe`.

## Repository structure

```text
KTANE_App/
├── ktane_test.py                # Main CLI application
├── maze.py                      # Maze identification and pathfinding
├── ktane_gui.py                 # Experimental Tkinter console
├── test.py                      # Experimental keypad GUI
├── KTANE_CLI_Toolkit.spec       # PyInstaller configuration
├── ktane_cli_toolkit.ico        # Application icon
├── assets/                      # Visual reference images
├── build/                       # Generated build files
└── dist/
    └── KTANE_CLI_Toolkit.exe
```

## Current limitations

- The CLI is the primary interface. The experimental Tkinter console still calls terminal-based functions, so it is not a complete graphical replacement.
- The keypad CLI opens a reference image rather than automatically solving symbols. A separate keypad GUI prototype exists in `test.py`.
- The maze component currently executes when imported, so invoking it repeatedly in the same CLI session may not rerun the solver.
- Some input and state edge cases are not fully handled, including excess strikes in Simon Says and wire-sequence occurrences beyond the lookup-table length.
- Timer and strike values are entered or tracked locally; they are not synchronized with the game.
- The repository does not include an automated test suite. Module results should be checked against the game's manual.

## Credits

- *Keep Talking and Nobody Explodes* is a game by Steel Crate Games.
- The maze component credits **@mingmingrr** in the source.
- This toolkit is an unofficial fan project and is not affiliated with the game's developers.
- No license file is included in the supplied repository.
