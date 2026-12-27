# Connect 4 Engine

A Connect 4 simulator and engine I'm building in Python to find the best way to beat your friends.

> **Status:** just getting started. Check the [roadmap](#roadmap) to see what's done and what's next.

## Why I'm Building This

I got the idea from the chess.com engine. I wanted to try making something like it, but chess is a lot to take on, so I picked a much simpler board game. Connect 4 takes a minute to learn, and there's still plenty of strategy in it.

I've also been curious about how people build simulations. I haven't made one like this before, so this project is how I'm learning.

## How It Works

```mermaid
flowchart LR
    A[Game rules and board] --> B[Bots play thousands of games]
    B --> C[Measure what wins]
    C --> D[Improve the engine]
    D --> B
    D --> E[Post-game analysis]
```

First I build the game itself. Then bots play each other thousands of times, I look at what wins, and I use that to improve the engine. Then the bots play again with the new version, and I keep going around that loop.

Once the engine is good enough, I'll use it to review games played by real people.

## Roadmap

### 1. Game and Board
- [X] Set up the board and drop pieces into columns
- [X] Block illegal moves
- [X] Detect wins (horizontal, vertical, diagonal) and draws
- [X] Show the board in a simple Python window

### 2. Simulation
- [ ] Make a bot that plays random moves, so I have something to beat
- [ ] Get two bots to play a full game on their own
- [ ] Run thousands of games in a row
- [ ] Save who won, who went first, and every move
- [ ] Plot win rates by strategy and by opening column

#### How I'm approaching it

I'm splitting the simulation into four small branches. Each one gets merged into `main` only when it works, so `main` always has a playable game.

| Step | Branch | What I'm building | How I know it works |
|---|---|---|---|
| 1 | `random-bot` | A bot that plays random moves, and a way to play against it in the window | I can beat it, and it never picks a full column |
| 2 | `simulate` | Two bots playing a full game, then thousands in a row | 10,000 games finish and the win counts add up |
| 3 | `save-games` | Saving who won, who went first, and every move | Replaying a saved game gives the same winner |
| 4 | `win-rate-charts` | Charts of win rates by strategy and by opening column | The charts match the saved counts |

Two rules I'm sticking to:

- **Every bot works the same way: board in, column out.** The window and the simulator can use any bot, so I can add smarter ones later without changing either.
-**Each bot goes first in half the games.** Going first might be an advantage, so an uneven split could make a bot look better than it is. I'll measure this myself in the simulation. 

### 3. Engine (Build, Test, Repeat)
- [ ] Start with simple rules: take a win, block a loss, prefer the center
- [ ] Look ahead with minimax
- [ ] Speed it up with alpha-beta pruning
- [ ] Try Monte Carlo Tree Search and see how it compares
- [ ] Play each version against the last one and keep the winner
- [ ] Pick the final engine

### 4. Post-Game Analysis
- [ ] Save a finished game and step through it move by move
- [ ] Show the engine's best response to each move
- [ ] Give each player an accuracy score based on how close they were to the best moves

### Later On
- [ ] Live analysis that suggests your best reply during a game
- [ ] A web version of the board

## What I'm Learning

| Concept | Description | Where it's used |
|---|---|---|
| Game state modelling | Turning a game into data, plus the rules that change it | Board |
| Monte Carlo simulation | Playing lots of games to see what usually happens | Simulation |
| Statistics | Figuring out if a strategy is better or just got lucky | Simulation |
| Feedback loops | Using the last round of results to decide what to change next | Simulation and engine |
| Heuristics | Rules of thumb for judging a position | Engine |
| Game trees and minimax | Looking ahead, assuming the other player makes their best move | Engine |
| Alpha-beta pruning | Skipping moves that can't change the decision | Engine |
| Monte Carlo Tree Search | Using simulated games to choose which moves to look at more closely | Engine |
| Performance optimization | Making the code faster so it can look further ahead | Engine |
| Testing | Making sure the rules work before I trust the results | Everywhere |
| Software design | Keeping the engine separate from the interface | Everywhere |

## Built With

Python, NumPy, Matplotlib, and pytest

