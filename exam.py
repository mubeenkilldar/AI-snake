import tkinter as tk
import random
import heapq

# ---------------- SETTINGS ---------------- #

WIDTH = 800
HEIGHT = 600
SIZE = 20

WIN_SCORE = 10
GAME_SPEED = 100

BACKGROUND = "#121212"
GRID = "#222222"

PLAYER_HEAD = "#00FF88"
PLAYER_BODY = "#00AA55"

AI_HEAD = "#00E5FF"
AI_BODY = "#0066FF"

FOOD_COLOR = "#FF5252"

# ---------------- WINDOW ---------------- #

root = tk.Tk()
root.title("Human vs AI Snake")

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BACKGROUND,
    highlightthickness=0
)
canvas.pack()

# ---------------- GAME VARIABLES ---------------- #

player_snake = [(100, 100)]
ai_snake = [(600, 400)]

player_score = 0
ai_score = 0

direction = (SIZE, 0)

food = (300, 300)

game_over = False
ai_path = []

pulse = 0
pulse_dir = 1

restart_btn = None

# ---------------- INPUT ---------------- #

def change_direction(event):
    global direction

    if event.keysym == "Up" and direction != (0, SIZE):
        direction = (0, -SIZE)

    elif event.keysym == "Down" and direction != (0, -SIZE):
        direction = (0, SIZE)

    elif event.keysym == "Left" and direction != (SIZE, 0):
        direction = (-SIZE, 0)

    elif event.keysym == "Right" and direction != (-SIZE, 0):
        direction = (SIZE, 0)

root.bind("<Key>", change_direction)

# ---------------- A* PATHFINDING ---------------- #

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def get_neighbors(node):

    x, y = node

    neighbors = [
        (x + SIZE, y),
        (x - SIZE, y),
        (x, y + SIZE),
        (x, y - SIZE)
    ]

    obstacles = player_snake + ai_snake

    valid = []

    for nx, ny in neighbors:

        if (
            0 <= nx < WIDTH and
            0 <= ny < HEIGHT and
            (nx, ny) not in obstacles
        ):
            valid.append((nx, ny))

    return valid

def astar(start, goal):

    open_set = []
    heapq.heappush(open_set, (0, start))

    came_from = {}
    g_score = {start: 0}

    while open_set:

        current = heapq.heappop(open_set)[1]

        if current == goal:

            path = []

            while current in came_from:
                path.append(current)
                current = came_from[current]

            path.reverse()
            return path

        for neighbor in get_neighbors(current):

            temp = g_score[current] + 1

            if neighbor not in g_score or temp < g_score[neighbor]:

                g_score[neighbor] = temp
                came_from[neighbor] = current

                f = temp + heuristic(neighbor, goal)

                heapq.heappush(open_set, (f, neighbor))

    return []

# ---------------- FOOD ---------------- #

def spawn_food():

    while True:

        new_food = (
            random.randint(0, (WIDTH // SIZE) - 1) * SIZE,
            random.randint(0, (HEIGHT // SIZE) - 1) * SIZE
        )

        if (
            new_food not in player_snake and
            new_food not in ai_snake
        ):
            return new_food

# ---------------- DRAW ---------------- #

def draw_grid():

    for x in range(0, WIDTH, SIZE):
        canvas.create_line(
            x, 0,
            x, HEIGHT,
            fill=GRID
        )

    for y in range(0, HEIGHT, SIZE):
        canvas.create_line(
            0, y,
            WIDTH, y,
            fill=GRID
        )

def draw():

    global pulse
    global pulse_dir

    canvas.delete("all")

    draw_grid()

    # HUD
    canvas.create_rectangle(
        0, 0,
        WIDTH, 40,
        fill="#111111",
        outline=""
    )

    canvas.create_text(
        120,
        20,
        text=f"PLAYER : {player_score}",
        fill=PLAYER_HEAD,
        font=("Consolas", 16, "bold")
    )

    canvas.create_text(
        WIDTH - 120,
        20,
        text=f"AI : {ai_score}",
        fill=AI_HEAD,
        font=("Consolas", 16, "bold")
    )

    # AI Path Visualization
    for x, y in ai_path:

        canvas.create_rectangle(
            x + 7,
            y + 7,
            x + 13,
            y + 13,
            fill="#00FFFF",
            outline=""
        )

    # Food Animation
    pulse += pulse_dir

    if pulse >= 4:
        pulse_dir = -1

    if pulse <= 0:
        pulse_dir = 1

    canvas.create_oval(
        food[0] - pulse,
        food[1] - pulse,
        food[0] + SIZE + pulse,
        food[1] + SIZE + pulse,
        fill=FOOD_COLOR,
        outline="yellow",
        width=2
    )

    # Player Snake
    for i, (x, y) in enumerate(player_snake):

        color = PLAYER_HEAD if i == 0 else PLAYER_BODY

        canvas.create_oval(
            x, y,
            x + SIZE,
            y + SIZE,
            fill=color,
            outline=""
        )

    # AI Snake
    for i, (x, y) in enumerate(ai_snake):

        color = AI_HEAD if i == 0 else AI_BODY

        canvas.create_oval(
            x, y,
            x + SIZE,
            y + SIZE,
            fill=color,
            outline=""
        )

# ---------------- END GAME ---------------- #

def end_game(message):

    global game_over
    global restart_btn

    game_over = True

    canvas.create_rectangle(
        0,
        0,
        WIDTH,
        HEIGHT,
        fill="black",
        stipple="gray50"
    )

    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 - 40,
        text=message,
        fill="gold",
        font=("Arial", 30, "bold")
    )

    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2,
        text="Game Over",
        fill="white",
        font=("Arial", 18)
    )

    restart_btn = tk.Button(
        root,
        text="Restart",
        font=("Arial", 14),
        command=restart_game
    )

    restart_btn.pack(pady=10)

# ---------------- RESTART ---------------- #

def restart_game():

    global player_snake
    global ai_snake
    global player_score
    global ai_score
    global food
    global game_over
    global direction
    global ai_path
    global restart_btn

    player_snake = [(100, 100)]
    ai_snake = [(600, 400)]

    player_score = 0
    ai_score = 0

    direction = (SIZE, 0)

    food = spawn_food()

    ai_path = []

    game_over = False

    if restart_btn:
        restart_btn.destroy()
        restart_btn = None

    move()

# ---------------- GAME LOOP ---------------- #

def move():

    global food
    global player_score
    global ai_score
    global ai_path

    if game_over:
        return

    # PLAYER MOVE
    px, py = player_snake[0]

    player_head = (
        px + direction[0],
        py + direction[1]
    )

    # AI MOVE
    ai_path = astar(ai_snake[0], food)

    if ai_path:
        ai_head = ai_path[0]
    else:
        end_game("PLAYER WINS!")
        return

    # WALL COLLISIONS

    if (
        player_head[0] < 0 or
        player_head[0] >= WIDTH or
        player_head[1] < 40 or
        player_head[1] >= HEIGHT
    ):
        end_game("AI WINS!")
        return

    if (
        ai_head[0] < 0 or
        ai_head[0] >= WIDTH or
        ai_head[1] < 40 or
        ai_head[1] >= HEIGHT
    ):
        end_game("PLAYER WINS!")
        return

    # BODY COLLISIONS

    if (
        player_head in player_snake or
        player_head in ai_snake
    ):
        end_game("AI WINS!")
        return

    if (
        ai_head in ai_snake or
        ai_head in player_snake
    ):
        end_game("PLAYER WINS!")
        return

    # MOVE SNAKES

    player_snake.insert(0, player_head)
    ai_snake.insert(0, ai_head)

    # EAT FOOD

    player_eat = player_head == food
    ai_eat = ai_head == food

    if player_eat:
        player_score += 1
        food = spawn_food()
    else:
        player_snake.pop()

    if ai_eat:
        ai_score += 1
        food = spawn_food()
    else:
        ai_snake.pop()

    # WIN CONDITIONS

    if player_score >= WIN_SCORE:
        end_game("PLAYER WINS!")
        return

    if ai_score >= WIN_SCORE:
        end_game("AI WINS!")
        return

    draw()

    root.after(GAME_SPEED, move)

# ---------------- START ---------------- #

food = spawn_food()

draw()
move()

root.mainloop()