
# AI Pathfinding Algorithm Visualizer

  

An interactive visualization tool that demonstrates **6 different pathfinding algorithms** in real-time. Watch as each algorithm explores the grid, navigates obstacles, and finds optimal (or near-optimal) paths from start to target.

  

## Features

  

✨ **Interactive Visualization**

- Real-time animation of pathfinding algorithms

- Color-coded visualization of explored nodes, frontier, and final path

- Watch algorithms compete on the same grid

  

🎮 **6 Algorithms Included**

-  **BFS** (Breadth-First Search) - Guaranteed shortest path

-  **DFS** (Depth-First Search) - Memory efficient

-  **UCS** (Uniform Cost Search) - Optimal for weighted graphs

-  **DLS** (Depth-Limited Search) - Explores within depth limit

-  **IDDFS** (Iterative Deepening DFS) - Shortest path with low memory

-  **Bidirectional Search** - Searches from both ends

  

⚙️ **Customizable Controls**

- 6 speed presets (0.1x to 3x)

- Adjustable depth limits for DLS and IDDFS

- Play/Pause and Reset functionality

  

## Grid Configuration

  

-  **Size:** 20×20 cells

-  **Start Position:** (2, 2) - Red marker

-  **Target Position:** (16, 13) - Purple marker

-  **Obstacles:** Vertical wall at column 10 blocking direct path

  

## Installation

  

### Requirements

- Python 3.7 or higher

- pygame

  

### Setup

  

1. Clone the repository:

```bash
git  clone  https://github.com/Belfizer/AI-Pathfinding-Visualizer.git

cd  AI-Pathfinding-Visualizer
```

  

2. Install dependencies:

```bash
pip  install  -r  requirements.txt
```

  

3. Run the application:

```bash
python  main.py
```

  

## How to Use

  

### Keyboard Controls

  

| Key | Action |

|-----|--------|

| **1-6** | Select algorithm (1=BFS, 2=DFS, 3=UCS, 4=DLS, 5=IDDFS, 6=Bidirectional) |

| **P** | Play/Pause animation |

| **R** | Reset and run current algorithm again |

| **SPACE** | Cycle through speed presets |

  

### Visual Guide

  

- 🔴 **Red (S)** - Starting position

- 🟣 **Purple (T)** - Target/destination

- 🟦 **Blue** - Explored nodes

- 🟨 **Yellow** - Frontier (nodes waiting to be explored)

- 🟩 **Green** - Final path found

- ⬜ **Gray** - Walls/obstacles

  

## Algorithm Overview

  

| Algorithm | Pros | Cons | Best For |

|-----------|------|------|----------|

| **BFS** | Shortest path guaranteed | High memory usage | Small grids, guaranteed optimal |

| **DFS** | Low memory usage | No shortest path guarantee | Memory-limited systems |

| **UCS** | Finds cheapest path | Similar to BFS overhead | Weighted graphs |

| **DLS** | Low memory, fast if target near | May not find target | When depth limit known |

| **IDDFS** | Shortest path + low memory | Revisits nodes | Balanced approach |

| **Bidirectional** | Faster convergence | Complex implementation | Large search spaces |
  
## Project Structure

  

```
├── main.py # Application entry point

├── gui.py # Pygame GUI and visualization

├── algorithms.py # All 6 pathfinding algorithms

├── movement.py # Grid and neighbor logic

├── requirements.txt # Python dependencies

├── README.md # This file
```

  

## Performance Notes

  

-  **Expected path length:** ~16 moves (due to wall obstruction)

-  **Speed settings affect visualization only**, not algorithm performance

- All algorithms find valid paths; some guarantee shortest, others don't

- Frontier nodes remaining after completion indicate unreachable areas (DLS with low limit)

  

## Troubleshooting

  

**Pygame won't install?**

```bash
pip  install  --upgrade  pygame
```

  

**Application crashes on startup?**

- Ensure Python 3.7+ is installed

- Check pygame installation: `pip list | findstr pygame`

  

**Algorithm not running?**

- Press 1-6 to select an algorithm first

- Press P to play/resume animation

  

## Authors

  

- Muhammad Hamza (23P-0568)

- Sadia (23F-0773)

  

## Course Information

  

-  **Course:** AI2002 - Artificial Intelligence

-  **University:** FAST NUCES

-  **Date:** February 2026

---
