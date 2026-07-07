import math
import random
import wave
from array import array

import pygame


class SoundEffects:
    def __init__(self):
        self.enabled = True
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
        except pygame.error:
            self.enabled = False

        self.sounds = {
            "paddle": self._make_sound(700, 0.08, 0.25, "square"),
            "brick": self._make_sound(1200, 0.05, 0.20, "sine"),
            "gun_fire": self._make_sound(900, 0.04, 0.18, "square"),
            "explode": self._make_sound(220, 0.10, 0.24, "sawtooth"),
            "life_lost": self._make_sound(220, 0.20, 0.18, "sawtooth"),
            "victory": self._make_sound(880, 0.25, 0.25, "sine"),
            "game_over": self._make_sound(180, 0.35, 0.22, "square"),
            "happy": self._make_sound(659.25, 0.30, 0.30, "sine"),
        }

    def _make_sound(self, frequency, duration, volume, waveform):
        sample_rate = 44100
        frames = int(sample_rate * duration)
        samples = []
        for i in range(frames):
            t = i / sample_rate
            if waveform == "square":
                value = 1.0 if math.sin(2 * math.pi * frequency * t) >= 0 else -1.0
            elif waveform == "sawtooth":
                value = 2.0 * (t * frequency - math.floor(t * frequency + 0.5))
            else:
                value = math.sin(2 * math.pi * frequency * t)
            envelope = 1.0 - (i / frames) * 0.35
            sample = int(32767 * volume * value * envelope)
            samples.append(max(-32768, min(32767, sample)))
        sound = pygame.mixer.Sound(buffer=array('h', samples).tobytes())
        sound.set_volume(0.35)
        return sound

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()


def generate_start_song_wav(wav_path="start_song.wav", sample_rate=44100):
    notes = [523.25, 659.25, 784.00, 659.25, 587.33, 523.25, 493.88, 523.25]
    note_duration = 0.18
    total_duration = len(notes) * note_duration + 0.15
    frames = int(total_duration * sample_rate)
    stereo = array('h')
    for i in range(frames):
        t = i / sample_rate
        note_index = int(t // note_duration)
        if note_index >= len(notes):
            freq, envelope = 0.0, 0.0
        else:
            freq = notes[note_index]
            local_t = t - note_index * note_duration
            envelope = max(0.0, 1.0 - local_t / note_duration)
            envelope *= 0.9 if local_t < note_duration * 0.9 else 0.1
            waveform = 0.35 * math.sin(2 * math.pi * freq * local_t)
            waveform += 0.12 * math.sin(2 * math.pi * freq * 2 * local_t)
            waveform *= envelope
            waveform *= 0.9 if note_index % 2 == 0 else 0.75
        sample = int(32767 * waveform)
        stereo.append(sample)
        stereo.append(sample)
    with wave.open(wav_path, "wb") as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(stereo.tobytes())


def generate_level_up_wav(wav_path="level_up.wav", sample_rate=44100):
    notes = [523.25, 659.25, 784.00, 1046.50, 880.00, 784.00, 659.25, 523.25]
    note_duration = 0.15
    total_duration = len(notes) * note_duration + 0.2
    frames = int(total_duration * sample_rate)
    stereo = array('h')
    for i in range(frames):
        t = i / sample_rate
        note_index = int(t // note_duration)
        if note_index >= len(notes):
            freq, envelope = 0.0, 0.0
        else:
            freq = notes[note_index]
            local_t = t - note_index * note_duration
            envelope = max(0.0, 1.0 - local_t / note_duration)
            envelope *= 0.9 if local_t < note_duration * 0.85 else 0.1
            waveform = 0.4 * math.sin(2 * math.pi * freq * local_t)
            waveform += 0.15 * math.sin(2 * math.pi * freq * 2 * local_t)
            waveform *= envelope
            waveform *= 1.0 if note_index % 2 == 0 else 0.85
        sample = int(32767 * waveform)
        stereo.append(sample)
        stereo.append(sample)
    with wave.open(wav_path, "wb") as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(stereo.tobytes())


class Paddle:
    def __init__(self, x, y, width, height, speed):
        self.rect = pygame.Rect(x, y, width, height)
        self.base_width = width
        self.speed = speed
        self.color = (220, 220, 255)
        self.shrink_flash_timer = 0.0
        self.shrink_flash_visible = True
        self.shrink_timer = 0.0

    def update(self, keys, dt, screen_width):
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed * dt
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed * dt
        self.rect.x = max(0, min(self.rect.x, screen_width - self.rect.width))
        if self.shrink_flash_timer > 0:
            self.shrink_flash_timer -= dt
            if self.shrink_flash_timer <= 0:
                self.shrink_flash_timer = 0.15
                self.shrink_flash_visible = not self.shrink_flash_visible
        if self.shrink_timer > 0:
            self.shrink_timer -= dt
            if self.shrink_timer <= 0:
                self.rect.width = self.base_width
                self.shrink_flash_timer = 0.0

    def draw(self, surface):
        if self.shrink_flash_timer <= 0 or self.shrink_flash_visible:
            pygame.draw.rect(surface, self.color, self.rect)
        elif self.shrink_timer > 0:
            pygame.draw.rect(surface, (255, 50, 50), self.rect)


class Ball:
    def __init__(self, x, y, radius, speed):
        self.radius = radius
        self.x = x
        self.y = y
        self.speed = speed
        self.vx = random.choice([-1, 1]) * speed * 0.7
        self.vy = -speed
        self.color = (255, 255, 255)
        self.last_collision = None

    def reset(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.choice([-1, 1]) * self.speed * 0.7
        self.vy = -self.speed

    def update(self, dt, paddle, bricks, screen_width, screen_height, speed_multiplier=1.0):
        self.x += self.vx * dt * speed_multiplier
        self.y += self.vy * dt * speed_multiplier
        if self.x - self.radius <= 0:
            self.x = self.radius
            self.vx = abs(self.vx)
        elif self.x + self.radius >= screen_width:
            self.x = screen_width - self.radius
            self.vx = -abs(self.vx)
        if self.y - self.radius <= 0:
            self.y = self.radius
            self.vy = abs(self.vy)
        paddle_rect = paddle.rect
        ball_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)
        if ball_rect.colliderect(paddle_rect) and self.vy > 0:
            hit_pos = (self.x - paddle_rect.centerx) / (paddle_rect.width / 2)
            self.vx = hit_pos * self.speed
            self.vy = -abs(self.vy)
            self.y = paddle_rect.y - self.radius
            self.last_collision = "paddle"
            return "paddle"
        for brick in [item for item in bricks if item.alive]:
            brick_rect = brick.rect
            if ball_rect.colliderect(brick_rect):
                overlap_left = abs(ball_rect.right - brick_rect.left)
                overlap_right = abs(ball_rect.left - brick_rect.right)
                overlap_top = abs(ball_rect.bottom - brick_rect.top)
                overlap_bottom = abs(ball_rect.top - brick_rect.bottom)
                min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)
                if min_overlap == overlap_left or min_overlap == overlap_right:
                    self.vx *= -1
                else:
                    self.vy *= -1
                brick.hit()
                self.last_collision = "brick"
                return ("brick", brick.rect.centerx, brick.rect.bottom)
        return None

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)


class Bonus:
    def __init__(self, x, y, kind):
        self.rect = pygame.Rect(x, y, 26, 18)
        self.kind = kind
        self.speed = 180
        if kind == "gun":
            self.color = (255, 215, 0)
        elif kind == "life":
            self.color = (100, 255, 100)
        elif kind == "slow":
            self.color = (100, 180, 255)
        else:
            self.color = (255, 100, 100)

    def update(self, dt):
        self.rect.y += self.speed * dt

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2)
        if self.kind == "life":
            pygame.draw.line(surface, (0, 0, 0), (self.rect.x + 13, self.rect.y + 4), (self.rect.x + 13, self.rect.y + 14), 2)
            pygame.draw.line(surface, (0, 0, 0), (self.rect.x + 7, self.rect.y + 9), (self.rect.x + 19, self.rect.y + 9), 2)
        elif self.kind == "slow":
            pygame.draw.line(surface, (0, 0, 0), (self.rect.x + 13, self.rect.y + 4), (self.rect.x + 13, self.rect.y + 14), 2)
            pygame.draw.line(surface, (0, 0, 0), (self.rect.x + 13, self.rect.y + 4), (self.rect.x + 19, self.rect.y + 9), 2)
            pygame.draw.line(surface, (0, 0, 0), (self.rect.x + 13, self.rect.y + 9), (self.rect.x + 19, self.rect.y + 4), 2)
        else:
            pygame.draw.line(surface, (0, 0, 0), (self.rect.x + 6, self.rect.y + 9), (self.rect.x + 20, self.rect.y + 9), 2)


class Brick:
    def __init__(self, x, y, width, height, color):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.alive = True
        self.hits = 1

    def hit(self):
        self.hits -= 1
        if self.hits <= 0:
            self.alive = False

    def draw(self, surface):
        if self.alive:
            pygame.draw.rect(surface, self.color, self.rect)
            pygame.draw.rect(surface, (150, 150, 150), self.rect, 1)


class Level:
    def __init__(self, level_num, screen_width=800, screen_height=600):
        self.level_num = level_num
        self.bricks = []
        rows = 4
        cols = 10
        brick_width = 70
        brick_height = 24
        padding_x = 10
        padding_y = 8
        start_x = 40
        start_y = 60
        max_width = screen_width - 2 * start_x
        max_height = screen_height - 2 * start_y
        if cols * brick_width + (cols - 1) * padding_x > max_width:
            brick_width = (max_width - (cols - 1) * padding_x) // cols
        if rows * brick_height + (rows - 1) * padding_y > max_height:
            brick_height = (max_height - (rows - 1) * padding_y) // rows
        colors = [(220, 80, 80), (240, 180, 80), (220, 220, 80), (80, 200, 80)]
        for row in range(rows):
            for col in range(cols):
                x = start_x + col * (brick_width + padding_x)
                y = start_y + row * (brick_height + padding_y)
                color = colors[row % len(colors)]
                self.bricks.append(Brick(x, y, brick_width, brick_height, color))

    def remaining(self):
        return sum(1 for b in self.bricks if b.alive)

    def clear(self):
        return all(not b.alive for b in self.bricks)


def main():
    pygame.init()
    screen_width, screen_height = 800, 600
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Breakout")
    clock = pygame.time.Clock()
    sounds = SoundEffects()
    generate_start_song_wav()
    generate_level_up_wav()
    level_up_music = pygame.mixer.Sound("level_up.wav")
    level_up_music.set_volume(0.35)
    font = pygame.font.SysFont("Arial", 28)
    big_font = pygame.font.SysFont("Arial", 48, True)

    def reset_game_state():
        nonlocal paddle, ball, level, lives, score, bonuses, gun_cooldown, gun_bonus_timer
        nonlocal gun_bullets, slow_timer, level_up_state, level_start_slow_timer, game_over
        paddle = Paddle(screen_width // 2 - 60, screen_height - 40, 120, 14, 400)
        ball = Ball(screen_width // 2, screen_height - 60, 10, 300)
        level = Level(1, screen_width, screen_height)
        lives = 3
        score = 0
        bonuses = []
        gun_cooldown = 0.0
        gun_bonus_timer = 0.0
        gun_bullets = []
        slow_timer = 0.0
        level_up_state = False
        level_start_slow_timer = 0.0
        game_over = False
        life_lost_state = False

    paddle = None
    ball = None
    level = None
    lives = 0
    score = 0
    bonuses = []
    gun_cooldown = 0.0
    gun_bonus_timer = 0.0
    gun_bullets = []
    slow_timer = 0.0
    level_up_state = False
    level_start_slow_timer = 0.0
    game_over = False
    started = False
    life_lost_state = False
    reset_game_state()
    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif not started and event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    started = True
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif game_over and event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    reset_game_state()
                    started = True
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif life_lost_state and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                life_lost_state = False
                ball.reset(screen_width // 2, screen_height - 60)
            elif level_up_state and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                level_up_state = False
                level_up_music.stop()
                ball.vx, ball.vy = ball.vx / 0.7, ball.vy / 0.7
                level_start_slow_timer = 2.0
        keys = pygame.key.get_pressed()
        if not started:
            screen.fill((15, 15, 25))
            title = big_font.render("Breakout", True, (255, 215, 0))
            subtitle = font.render("Press ENTER or SPACE to start", True, (240, 240, 240))
            hint = font.render("ESC to quit", True, (180, 180, 180))
            screen.blit(title, (screen_width // 2 - title.get_width() // 2, screen_height // 2 - 60))
            screen.blit(subtitle, (screen_width // 2 - subtitle.get_width() // 2, screen_height // 2 + 10))
            screen.blit(hint, (screen_width // 2 - hint.get_width() // 2, screen_height // 2 + 50))
            pygame.display.flip()
            continue
        if game_over:
            screen.fill((15, 15, 25))
            overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            screen.blit(overlay, (0, 0))
            title = big_font.render("Game Over", True, (255, 90, 90))
            sub = font.render("Press ENTER or SPACE to play again", True, (240, 240, 240))
            hint = font.render("ESC to quit", True, (200, 200, 200))
            screen.blit(title, (screen_width // 2 - title.get_width() // 2, screen_height // 2 - 40))
            screen.blit(sub, (screen_width // 2 - sub.get_width() // 2, screen_height // 2 + 20))
            screen.blit(hint, (screen_width // 2 - hint.get_width() // 2, screen_height // 2 + 60))
            pygame.display.flip()
            continue
        if life_lost_state:
            screen.fill((15, 15, 25))
            overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            screen.blit(overlay, (0, 0))
            title = big_font.render("Life Lost", True, (255, 90, 90))
            sub = font.render("Press SPACE to continue", True, (240, 240, 240))
            screen.blit(title, (screen_width // 2 - title.get_width() // 2, screen_height // 2 - 40))
            screen.blit(sub, (screen_width // 2 - sub.get_width() // 2, screen_height // 2 + 20))
            pygame.display.flip()
            continue
        if level_up_state:
            continue
        gun_cooldown = max(0, gun_cooldown - dt)
        gun_bonus_timer = max(0, gun_bonus_timer - dt)
        if gun_bonus_timer > 0 and gun_cooldown <= 0 and keys[pygame.K_SPACE]:
            if len(gun_bullets) < 3:
                gun_bullets.append([paddle.rect.centerx, paddle.rect.y])
                sounds.play("gun_fire")
                gun_cooldown = 0.15
        for bullet in gun_bullets[:]:
            bullet[1] -= 400 * dt
            for brick in level.bricks:
                if brick.alive and brick.rect.collidepoint(bullet[0], bullet[1]):
                    brick.hit()
                    gun_bullets.remove(bullet)
                    score += 50
                    sounds.play("explode")
                    break
            else:
                if bullet[1] < 0:
                    gun_bullets.remove(bullet)
        for bonus in bonuses[:]:
            bonus.update(dt)
            if bonus.rect.colliderect(paddle.rect):
                if bonus.kind == "gun":
                    gun_bonus_timer = 15.0
                    sounds.play("happy")
                elif bonus.kind == "shrink":
                    paddle.rect.width = int(paddle.rect.width * 0.7)
                    paddle.shrink_timer = 10.0
                    paddle.shrink_flash_timer = 0.12
                    sounds.play("happy")
                elif bonus.kind == "life":
                    lives += 1
                    sounds.play("happy")
                elif bonus.kind == "slow":
                    slow_timer = 15.0
                    sounds.play("happy")
                bonuses.remove(bonus)
            elif bonus.rect.y > screen_height:
                bonuses.remove(bonus)
        speed_multiplier = 1.0
        if slow_timer > 0:
            slow_timer -= dt
            speed_multiplier = 0.8
        if level_start_slow_timer > 0:
            level_start_slow_timer -= dt
            speed_multiplier = min(speed_multiplier, 0.7)
        result = ball.update(dt, paddle, level.bricks, screen_width, screen_height, speed_multiplier)
        if result:
            if result == "paddle":
                sounds.play("paddle")
            elif isinstance(result, tuple) and result[0] == "brick":
                _, brick_x, brick_y = result
                score += 100
                sounds.play("brick")
                drop_roll = random.random()
                if drop_roll < 0.08:
                    bonuses.append(Bonus(brick_x - 13, brick_y, "shrink"))
                elif drop_roll < 0.14:
                    bonuses.append(Bonus(brick_x - 13, brick_y, "slow"))
                elif drop_roll < 0.17:
                    bonuses.append(Bonus(brick_x - 13, brick_y, "life"))
                elif drop_roll < 0.20:
                    bonuses.append(Bonus(brick_x - 13, brick_y, "gun"))
        paddle.update(keys, dt, screen_width)
        if ball.y - ball.radius > screen_height:
            lives -= 1
            sounds.play("life_lost")
            if lives <= 0:
                game_over = True
                ball.vx = 0
                ball.vy = 0
            else:
                ball.vx = 0
                ball.vy = 0
                life_lost_state = True
        if level.clear():
            level_up_state = True
            ball.vx, ball.vy = ball.vx * 0.7, ball.vy * 0.7
            level_up_music.play()
            level = Level(level.level_num + 1, screen_width, screen_height)
        screen.fill((15, 15, 25))
        paddle.draw(screen)
        ball.draw(screen)
        for brick in level.bricks:
            brick.draw(screen)
        for bonus in bonuses:
            bonus.draw(screen)
        for bullet in gun_bullets:
            pygame.draw.rect(screen, (255, 215, 0), (bullet[0] - 2, bullet[1] - 6, 4, 12))
        score_surf = font.render(f"Score: {score}", True, (200, 200, 200))
        lives_surf = font.render(f"Lives: {lives}", True, (200, 200, 200))
        level_surf = font.render(f"Level: {level.level_num}", True, (200, 200, 200))
        screen.blit(score_surf, (10, 10))
        screen.blit(lives_surf, (10, 40))
        screen.blit(level_surf, (screen_width - level_surf.get_width() - 10, 10))
        if level_up_state:
            overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            level_surf = big_font.render(f"Level {level.level_num}!", True, (255, 215, 0))
            cont_surf = font.render("Press SPACE to continue", True, (255, 255, 255))
            screen.blit(level_surf, (screen_width // 2 - level_surf.get_width() // 2, screen_height // 2 - 40))
            screen.blit(cont_surf, (screen_width // 2 - cont_surf.get_width() // 2, screen_height // 2 + 20))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
