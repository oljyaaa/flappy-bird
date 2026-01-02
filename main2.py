
from pygame import *
from random import randint

# pip install sounddevice numpy pygame
import sounddevice as sd
import numpy as np


# ===================== АУДІО (ГОЛОС) =====================
sr = 16000
block = 256
mic_level = 0.0

def audio_cb(indata, frames, time, status):
    global mic_level
    if status:
        return
    rms = float(np.sqrt(np.mean(indata ** 2)))
    mic_level = 0.85 * mic_level + 0.15 * rms


# ===================== ІНІЦІАЛІЗАЦІЯ =====================
init()
window_size = 1200, 800
window = display.set_mode(window_size)
clock = time.Clock()


# ===================== ШРИФТИ =====================
title_font = font.Font(None, 90)
menu_font = font.Font(None, 50)
main_font = font.Font(None, 100)
game_over_font = font.Font(None, 80)


# ===================== ГРАВЕЦЬ =====================
player_rect = Rect(150, window_size[1] // 2 - 100, 100, 100)


# ===================== ТРУБИ =====================
def generate_pipes(count, start_x, pipe_width=140, gap=280,
                   min_height=50, max_height=440, distance=650):
    pipes = []
    current_x = start_x
    for _ in range(count):
        height = randint(min_height, max_height)
        top_pipe = Rect(current_x, 0, pipe_width, height)
        bottom_pipe = Rect(
            current_x,
            height + gap,
            pipe_width,
            window_size[1] - (height + gap)
        )
        pipes.extend([top_pipe, bottom_pipe])
        current_x += distance
    return pipes

score = 0
lose = False

y_vel = 0.0
gravity = 0.6
THRESH = 0.001
IMPULSE = -8.0

pies = generate_pipes(150, window_size[0])

control_mode = None


# ===================== МЕНЮ ВИБОРУ =====================
def draw_menu():
    window.fill('sky blue')

    title = title_font.render("CHOOSE CONTROL MODE", True, 'black')
    window.blit(title, title.get_rect(center=(600, 200)))

    voice = menu_font.render("Press G — Voice control", True, 'black')
    keyboard = menu_font.render("Press K — Keyboard control", True, 'black')

    window.blit(voice, voice.get_rect(center=(600, 350)))
    window.blit(keyboard, keyboard.get_rect(center=(600, 420)))

    display.update()


# ===================== ГОЛОВНИЙ ЦИКЛ =====================
with sd.InputStream(samplerate=sr, channels=1, blocksize=block, callback=audio_cb):
    while True:

        # ===================== МЕНЮ =====================
        if control_mode is None:
            draw_menu()
            for e in event.get():
                if e.type == QUIT:
                    quit()
                    exit()
                if e.type == KEYDOWN:
                    if e.key == K_g:
                        control_mode = 'voice'
                    if e.key == K_k:
                        control_mode = 'keyboard'
            clock.tick(60)
            continue

        # ===================== ПОДІЇ =====================
        for e in event.get():
            if e.type == QUIT:
                quit()
                exit()

        keys = key.get_pressed()

        # ===================== РУХ ГРАВЦЯ =====================
        if not lose:

            # ===== вибір керування =====
            if control_mode == 'voice':
                if mic_level > THRESH:
                    y_vel = IMPULSE

            if control_mode == 'keyboard':
                if keys[K_w]:
                    y_vel = IMPULSE
                if keys[K_s]:
                    y_vel += 1.5

            y_vel += gravity
            player_rect.y += int(y_vel)

        # ===================== МАЛЮВАННЯ =====================
        window.fill('sky blue')
        draw.rect(window, 'red', player_rect)

        for pie in pies[:]:
            if not lose:
                pie.x -= 10
            draw.rect(window, 'green', pie)

            if pie.x <= -140:
                pies.remove(pie)
                score += 0.5

            if player_rect.colliderect(pie):
                lose = True

        if len(pies) < 8:
            last_x = pies[-1].x if pies else window_size[0]
            pies += generate_pipes(10, last_x + 650)

        # ===================== РАХУНОК =====================
        score_text = main_font.render(f'{int(score)}', True, 'black')
        window.blit(
            score_text,
            (window_size[0] // 2 - score_text.get_width() // 2, 40)
        )

        # ===================== МЕЖІ =====================
        if player_rect.bottom > window_size[1]:
            player_rect.bottom = window_size[1]
            y_vel = 0.0
            lose = True

        if player_rect.top < 0:
            player_rect.top = 0
            y_vel = 0.0

        # ===================== GAME OVER =====================
        if lose:
            lose_text = game_over_font.render("Game Over! Press R", True, 'red')
            window.blit(
                lose_text,
                lose_text.get_rect(center=(600, 400))
            )

        # ===================== RESET =====================
        if keys[K_r] and lose:
            lose = False
            score = 0
            y_vel = 0.0
            player_rect.y = window_size[1] // 2 - 100
            pies = generate_pipes(150, window_size[0])

        display.update()
        clock.tick(60)
