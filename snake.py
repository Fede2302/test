#!/usr/bin/env python3
import curses
import random
import time

def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_CYAN, curses.COLOR_BLACK)

    sh, sw = stdscr.getmaxyx()
    if sh < 20 or sw < 40:
        stdscr.addstr(0, 0, "Terminal too small! Need at least 40x20.")
        stdscr.refresh()
        time.sleep(2)
        return

    win_h, win_w = min(sh - 2, 30), min(sw - 2, 60)
    win_y, win_x = (sh - win_h) // 2, (sw - win_w) // 2
    win = curses.newwin(win_h, win_w, win_y, win_x)
    win.keypad(True)
    win.timeout(100)

    snake = [[win_h // 2, win_w // 4 + i] for i in range(3, 0, -1)]
    direction = curses.KEY_RIGHT
    score = 0

    def place_food():
        while True:
            fy = random.randint(1, win_h - 2)
            fx = random.randint(1, win_w - 2)
            if [fy, fx] not in snake:
                return [fy, fx]

    food = place_food()

    def draw():
        win.clear()
        win.border()
        win.attron(curses.color_pair(2))
        win.addch(food[0], food[1], "●")
        win.attroff(curses.color_pair(2))
        for i, seg in enumerate(snake):
            color = curses.color_pair(1)
            ch = "█" if i == 0 else "▓"
            win.attron(color)
            try:
                win.addch(seg[0], seg[1], ch)
            except curses.error:
                pass
            win.attroff(color)
        win.attron(curses.color_pair(3))
        win.addstr(0, 2, f" Score: {score} ")
        win.attroff(curses.color_pair(3))
        win.refresh()

    def show_screen(title, subtitle):
        stdscr.clear()
        ty = sh // 2 - 2
        stdscr.attron(curses.color_pair(4))
        stdscr.addstr(ty,     (sw - len(title)) // 2,    title)
        stdscr.attroff(curses.color_pair(4))
        stdscr.attron(curses.color_pair(3))
        stdscr.addstr(ty + 1, (sw - len(subtitle)) // 2, subtitle)
        stdscr.attroff(curses.color_pair(3))
        stdscr.addstr(ty + 3, (sw - 26) // 2, "Press ENTER to play, Q to quit")
        stdscr.refresh()
        while True:
            key = stdscr.getch()
            if key in (ord("\n"), ord("\r"), curses.KEY_ENTER):
                return True
            if key in (ord("q"), ord("Q")):
                return False

    DIRS = {
        curses.KEY_UP:    [-1,  0],
        curses.KEY_DOWN:  [ 1,  0],
        curses.KEY_LEFT:  [ 0, -1],
        curses.KEY_RIGHT: [ 0,  1],
    }
    OPPOSITE = {
        curses.KEY_UP: curses.KEY_DOWN,
        curses.KEY_DOWN: curses.KEY_UP,
        curses.KEY_LEFT: curses.KEY_RIGHT,
        curses.KEY_RIGHT: curses.KEY_LEFT,
    }

    if not show_screen("  SNAKE  ", "Use arrow keys to move"):
        return

    while True:
        draw()
        key = win.getch()

        if key in (ord("q"), ord("Q")):
            break
        if key in DIRS and key != OPPOSITE.get(direction):
            direction = key

        dy, dx = DIRS[direction]
        head = [snake[0][0] + dy, snake[0][1] + dx]

        # Wall collision
        if head[0] <= 0 or head[0] >= win_h - 1 or head[1] <= 0 or head[1] >= win_w - 1:
            break
        # Self collision
        if head in snake:
            break

        snake.insert(0, head)

        if head == food:
            score += 10
            food = place_food()
            win.timeout(max(50, 100 - score // 5))
        else:
            snake.pop()

    if show_screen("  GAME OVER  ", f"Final score: {score}"):
        curses.endwin()
        curses.wrapper(main)


if __name__ == "__main__":
    curses.wrapper(main)
