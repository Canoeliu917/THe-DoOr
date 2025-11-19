import pygame
import sys
import random
import math
import time
from pygame import gfxdraw

# 初始化pygame
pygame.init()
pygame.mixer.init()

# 屏幕设置
WIDTH, HEIGHT = 800, 600
SCREEN_SCALE = 1.3  # 将画面缩小一倍（相对逻辑分辨率）
window = pygame.display.set_mode((int(WIDTH * SCREEN_SCALE), int(HEIGHT * SCREEN_SCALE)))
screen = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
pygame.display.set_caption("弹弹砖块破坏者")

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 255, 50)
ORANGE = (255, 150, 50)
PURPLE = (180, 50, 230)
CYAN = (50, 255, 255)
PINK = (255, 100, 180)
LIGHT_BLUE = (100, 200, 255)
DARK_BLUE = (20, 30, 70)
GRAY = (150, 150, 150)

# 游戏参数
clock = pygame.time.Clock()
FPS = 120

# 创建简单的音效
def create_beep_sound(frequency=440, duration=100):
    sample_rate = 44100
    n_samples = int(round(duration * 0.001 * sample_rate))
    buf = numpy.zeros((n_samples, 2), dtype=numpy.int16)
    max_sample = 2**(16 - 1) - 1
    for s in range(n_samples):
        t = float(s) / sample_rate
        buf[s][0] = int(round(max_sample * math.sin(2 * math.pi * frequency * t)))
        buf[s][1] = int(round(max_sample * math.sin(2 * math.pi * frequency * t)))
    return pygame.sndarray.make_sound(buf)

try:
    import numpy
    bounce_sound = create_beep_sound(523, 50)  # C5
    brick_sound = create_beep_sound(659, 50)   # E5
    power_sound = create_beep_sound(784, 100)  # G5
    game_over_sound = create_beep_sound(220, 500)  # A3
    level_up_sound = create_beep_sound(1047, 200)  # C6
except:
    # 如果numpy不可用，创建空的音效对象
    bounce_sound = pygame.mixer.Sound(buffer=bytearray())
    brick_sound = pygame.mixer.Sound(buffer=bytearray())
    power_sound = pygame.mixer.Sound(buffer=bytearray())
    game_over_sound = pygame.mixer.Sound(buffer=bytearray())
    level_up_sound = pygame.mixer.Sound(buffer=bytearray())

# 粒子效果类
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 6)
        self.speed_x = random.uniform(-4, 4)
        self.speed_y = random.uniform(-4, 4)
        self.life = random.randint(20, 40)
        self.gravity = 0.1
       
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += self.gravity
        self.life -= 1
        self.size = max(0, self.size - 0.1)
        return self.life <= 0
       
    def draw(self, surface):
        alpha = min(255, self.life * 6)
        color_with_alpha = (*self.color, alpha)
        gfxdraw.filled_circle(surface, int(self.x), int(self.y), int(self.size), color_with_alpha)

# 挡板类
class Paddle:
    def __init__(self):
        self.width = 120
        self.height = 20
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 50
        self.speed = 10
        self.color = BLUE
        self.power_timer = 0
        self.power_type = None
        self.glow_effect = 0
        self.glow_direction = 1
        self.sticky = False
       
    def draw(self):
        # 绘制发光效果
        if self.power_timer > 0:
            self.glow_effect += 0.1 * self.glow_direction
            if self.glow_effect > 1 or self.glow_effect < 0:
                self.glow_direction *= -1
           
            glow_color = (
                min(255, self.color[0] + int(50 * self.glow_effect)),
                min(255, self.color[1] + int(50 * self.glow_effect)),
                min(255, self.color[2] + int(50 * self.glow_effect))
            )
        else:
            glow_color = self.color
           
        # 绘制挡板主体
        pygame.draw.rect(screen, glow_color, (self.x, self.y, self.width, self.height), border_radius=10)
       
        # 绘制挡板边缘高光
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, 4), border_radius=10)
       
        # 绘制粘性挡板的特效
        if self.sticky:
            for i in range(5):
                dot_x = self.x + (i+1) * self.width // 6
                pygame.draw.circle(screen, YELLOW, (dot_x, self.y + self.height//2), 3)
       
    def move(self, direction):
        if direction == "left" and self.x > 0:
            self.x -= self.speed
        if direction == "right" and self.x < WIDTH - self.width:
            self.x += self.speed
           
    def update_power(self):
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer == 0:
                self.reset_power()
               
    def reset_power(self):
        self.width = 120
        self.speed = 10
        self.color = BLUE
        self.sticky = False
        self.power_type = None
       
    def activate_power(self, power_type):
        self.power_type = power_type
        if power_type == "long_paddle":
            self.width = 180
            self.color = GREEN
            self.power_timer = 600  # 10秒
        elif power_type == "short_paddle":
            self.width = 80
            self.color = RED
            self.power_timer = 300  # 5秒
        elif power_type == "fast_paddle":
            self.speed = 15
            self.color = CYAN
            self.power_timer = 450  # 7.5秒
        elif power_type == "sticky_paddle":
            self.sticky = True
            self.color = YELLOW
            self.power_timer = 450  # 7.5秒

# 球类
class Ball:
    def __init__(self):
        self.radius = 12
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.dx = random.choice([-5, -4, 4, 5])
        self.dy = -5
        self.color = RED
        self.active = True
        self.stuck = False
        self.trail_particles = []
        self.speed_multiplier = 1.0
       
    def draw(self):
        # 绘制拖尾效果
        for particle in self.trail_particles[:]:
            if particle.update():
                self.trail_particles.remove(particle)
            else:
                particle.draw(screen)
       
        # 绘制球体
        gfxdraw.filled_circle(screen, int(self.x), int(self.y), self.radius, self.color)
       
        # 绘制球体高光
        gfxdraw.filled_circle(screen, int(self.x - self.radius/3), int(self.y - self.radius/3), self.radius//3, WHITE)
       
        # 绘制粘性球的指示器
        if self.stuck:
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius + 3, 2)
       
    def move(self):
        # 添加拖尾粒子
        if random.random() < 0.7:
            self.trail_particles.append(Particle(self.x, self.y, self.color))
           
        if not self.stuck:
            self.x += self.dx * self.speed_multiplier
            self.y += self.dy * self.speed_multiplier
       
        # 边界碰撞检测
        if self.x <= self.radius or self.x >= WIDTH - self.radius:
            self.dx = -self.dx
            bounce_sound.play()
        if self.y <= self.radius:
            self.dy = -self.dy
            bounce_sound.play()
           
        # 掉落检测
        if self.y >= HEIGHT + self.radius:
            self.active = False
           
    def collide_paddle(self, paddle):
        if (self.y + self.radius >= paddle.y and
            self.y - self.radius <= paddle.y + paddle.height and
            self.x + self.radius >= paddle.x and
            self.x - self.radius <= paddle.x + paddle.width):
           
            # 粘性挡板逻辑
            if paddle.sticky and not self.stuck:
                self.stuck = True
                return True
               
            # 根据击中挡板的位置改变反弹角度
            relative_intersect_x = (paddle.x + (paddle.width / 2)) - self.x
            normalized_relative_intersect_x = relative_intersect_x / (paddle.width / 2)
            bounce_angle = normalized_relative_intersect_x * (math.pi / 3)  # 最大60度角
           
            self.dx = -6 * math.sin(bounce_angle) * self.speed_multiplier
            self.dy = -6 * math.cos(bounce_angle) * self.speed_multiplier
           
            bounce_sound.play()
            return True
        return False
   
    def release(self):
        if self.stuck:
            self.stuck = False
            self.dy = -5 * self.speed_multiplier

# 砖块类
class Brick:
    def __init__(self, x, y, color, hits=1, special=False):
        self.width = 75
        self.height = 30
        self.x = x
        self.y = y
        self.color = color
        self.hits = hits
        self.max_hits = hits
        self.particles = []
        self.special = special
        self.pulse = 0
        self.pulse_direction = 1
       
    def draw(self):
        # 特殊砖块的脉冲效果
        if self.special:
            self.pulse += 0.05 * self.pulse_direction
            if self.pulse > 1 or self.pulse < 0:
                self.pulse_direction *= -1
               
            pulse_color = (
                min(255, self.color[0] + int(50 * self.pulse)),
                min(255, self.color[1] + int(50 * self.pulse)),
                min(255, self.color[2] + int(50 * self.pulse))
            )
        else:
            pulse_color = self.color
           
        # 根据剩余生命值调整颜色亮度
        r, g, b = pulse_color
        factor = 0.5 + (self.hits / self.max_hits) * 0.5
        draw_color = (min(255, int(r * factor)), min(255, int(g * factor)), min(255, int(b * factor)))
       
        # 绘制砖块主体
        pygame.draw.rect(screen, draw_color, (self.x, self.y, self.width, self.height), border_radius=5)
       
        # 绘制砖块边框
        pygame.draw.rect(screen, BLACK, (self.x, self.y, self.width, self.height), 2, border_radius=5)
       
        # 绘制砖块内部细节
        pygame.draw.rect(screen, (draw_color[0]//2, draw_color[1]//2, draw_color[2]//2),
                        (self.x + 5, self.y + 5, self.width - 10, self.height - 10), border_radius=3)
       
        # 绘制生命值指示器
        if self.max_hits > 1:
            life_width = (self.width - 10) * (self.hits / self.max_hits)
            life_color = GREEN if self.hits > self.max_hits/2 else YELLOW if self.hits > 1 else RED
            pygame.draw.rect(screen, life_color, (self.x + 5, self.y + self.height - 7, life_width, 3), border_radius=2)
           
        # 绘制特殊砖块标识
        if self.special:
            pygame.draw.circle(screen, WHITE, (self.x + self.width//2, self.y + self.height//2), 5)
           
        # 绘制粒子效果
        for particle in self.particles[:]:
            if particle.update():
                self.particles.remove(particle)
            else:
                particle.draw(screen)
       
    def create_particles(self):
        for _ in range(10):
            self.particles.append(Particle(
                self.x + random.randint(0, self.width),
                self.y + random.randint(0, self.height),
                self.color
            ))
           
    def collide_ball(self, ball):
        if (ball.y - ball.radius <= self.y + self.height and
            ball.y + ball.radius >= self.y and
            ball.x + ball.radius >= self.x and
            ball.x - ball.radius <= self.x + self.width):
           
            # 确定从哪边碰撞
            dx1 = abs(ball.x - self.x)
            dx2 = abs(ball.x - (self.x + self.width))
            dy1 = abs(ball.y - self.y)
            dy2 = abs(ball.y - (self.y + self.height))
           
            min_dist = min(dx1, dx2, dy1, dy2)
           
            if min_dist == dx1 or min_dist == dx2:
                ball.dx = -ball.dx
            else:
                ball.dy = -ball.dy
               
            self.hits -= 1
            brick_sound.play()
           
            # 创建粒子效果
            self.create_particles()
           
            return self.hits <= 0
        return False

# 道具类
class PowerUp:
    def __init__(self, x, y, power_type):
        self.width = 30
        self.height = 30
        self.x = x
        self.y = y
        self.power_type = power_type
        self.speed = 3
        self.active = True
        self.rotation = 0
        self.glow_effect = 0
        self.glow_direction = 1
       
        if power_type == "long_paddle":
            self.color = GREEN
        elif power_type == "short_paddle":
            self.color = RED
        elif power_type == "fast_paddle":
            self.color = CYAN
        elif power_type == "sticky_paddle":
            self.color = YELLOW
        elif power_type == "extra_ball":
            self.color = ORANGE
        elif power_type == "slow_ball":
            self.color = PURPLE
        elif power_type == "fast_ball":
            self.color = PINK
           
    def draw(self):
        # 更新发光效果
        self.glow_effect += 0.1 * self.glow_direction
        if self.glow_effect > 1 or self.glow_effect < 0:
            self.glow_direction *= -1
           
        glow_color = (
            min(255, self.color[0] + int(50 * self.glow_effect)),
            min(255, self.color[1] + int(50 * self.glow_effect)),
            min(255, self.color[2] + int(50 * self.glow_effect))
        )
       
        # 绘制道具底座
        pygame.draw.rect(screen, glow_color, (self.x, self.y, self.width, self.height), border_radius=8)
       
        # 绘制道具图标
        if self.power_type == "long_paddle":
            pygame.draw.rect(screen, WHITE, (self.x + 5, self.y + 12, self.width - 10, 6), border_radius=3)
        elif self.power_type == "short_paddle":
            pygame.draw.rect(screen, WHITE, (self.x + 10, self.y + 12, self.width - 20, 6), border_radius=3)
        elif self.power_type == "fast_paddle":
            pygame.draw.polygon(screen, WHITE, [(self.x + 10, self.y + 10),
                                              (self.x + self.width - 10, self.y + self.height//2),
                                              (self.x + 10, self.y + self.height - 10)])
        elif self.power_type == "sticky_paddle":
            pygame.draw.circle(screen, WHITE, (self.x + self.width//2, self.y + self.height//2), 8)
            pygame.draw.circle(screen, self.color, (self.x + self.width//2, self.y + self.height//2), 5)
        elif self.power_type == "extra_ball":
            pygame.draw.circle(screen, WHITE, (self.x + self.width//2, self.y + self.height//2), 8)
            pygame.draw.circle(screen, self.color, (self.x + self.width//2, self.y + self.height//2), 5)
        elif self.power_type == "slow_ball":
            pygame.draw.circle(screen, WHITE, (self.x + self.width//2, self.y + self.height//2), 8)
            pygame.draw.line(screen, WHITE, (self.x + 8, self.y + self.height//2),
                            (self.x + self.width - 8, self.y + self.height//2), 3)
        elif self.power_type == "fast_ball":
            pygame.draw.circle(screen, WHITE, (self.x + self.width//2, self.y + self.height//2), 8)
            pygame.draw.line(screen, WHITE, (self.x + self.width//2, self.y + 8),
                            (self.x + self.width//2, self.y + self.height - 8), 3)
           
        # 更新旋转
        self.rotation = (self.rotation + 2) % 360
           
    def move(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.active = False
           
    def collide_paddle(self, paddle):
        if (self.y + self.height >= paddle.y and
            self.y <= paddle.y + paddle.height and
            self.x + self.width >= paddle.x and
            self.x <= paddle.x + paddle.width):
            power_sound.play()
            return True
        return False

# 游戏类
class Game:
    def __init__(self):
        self.paddle = Paddle()
        self.balls = [Ball()]
        self.bricks = []
        self.power_ups = []
        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.game_won = False
        self.particles = []
        self.combo = 0
        self.combo_timer = 0
        self.create_bricks()
       
    def create_bricks(self):
        self.bricks = []
        colors = [RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE, CYAN, PINK]
       
        for row in range(6):
            for col in range(9):
                x = col * 80 + 25
                y = row * 35 + 50
                color = colors[(row * 2 + col) % len(colors)]
                hits = 1 + (row // 2)  # 越下面的砖块需要更多击打次数
               
                # 随机生成特殊砖块
                special = random.random() < 0.1  # 10%的概率
               
                self.bricks.append(Brick(x, y, color, hits, special))
               
    def update(self):
        # 更新挡板
        self.paddle.update_power()
       
        # 更新连击计时器
        if self.combo_timer > 0:
            self.combo_timer -= 1
        else:
            self.combo = 0
           
        # 更新球
        for ball in self.balls[:]:
            ball.move()
           
            # 检测与挡板的碰撞
            if ball.collide_paddle(self.paddle):
                continue
               
            # 检测与砖块的碰撞
            brick_hit = False
            for brick in self.bricks[:]:
                if brick.collide_ball(ball):
                    self.score += 10 * brick.max_hits
                    self.combo += 1
                    self.combo_timer = 60  # 1秒内连击有效
                   
                    # 连击奖励
                    if self.combo >= 5:
                        self.score += self.combo * 5
                   
                    # 特殊砖块必定掉落道具
                    if brick.special or random.random() < 0.15:  # 15%的概率
                        power_types = ["long_paddle", "short_paddle", "fast_paddle", "sticky_paddle",
                                      "extra_ball", "slow_ball", "fast_ball"]
                        weights = [20, 5, 15, 10, 25, 10, 15]  # 不同道具的权重
                        power_type = random.choices(power_types, weights=weights)[0]
                        self.power_ups.append(PowerUp(brick.x + brick.width//2, brick.y, power_type))
                   
                    if brick.hits <= 0:
                        self.bricks.remove(brick)
                    brick_hit = True
                    break
                   
            # 检测球是否掉落
            if not ball.active:
                self.balls.remove(ball)
                # 创建球消失的粒子效果
                for _ in range(15):
                    self.particles.append(Particle(ball.x, ball.y, ball.color))
                self.combo = 0  # 重置连击
               
        # 如果没有活动的球，减少生命值并重置
        if len(self.balls) == 0:
            self.lives -= 1
            if self.lives > 0:
                self.balls = [Ball()]
                self.paddle.reset_power()
            else:
                self.game_over = True
                game_over_sound.play()
               
        # 更新道具
        for power_up in self.power_ups[:]:
            power_up.move()
           
            if power_up.collide_paddle(self.paddle):
                if power_up.power_type == "long_paddle":
                    self.paddle.activate_power("long_paddle")
                elif power_up.power_type == "short_paddle":
                    self.paddle.activate_power("short_paddle")
                elif power_up.power_type == "fast_paddle":
                    self.paddle.activate_power("fast_paddle")
                elif power_up.power_type == "sticky_paddle":
                    self.paddle.activate_power("sticky_paddle")
                elif power_up.power_type == "extra_ball":
                    # 添加一个新球
                    new_ball = Ball()
                    new_ball.x = self.paddle.x + self.paddle.width // 2
                    new_ball.y = self.paddle.y - 20
                    self.balls.append(new_ball)
                elif power_up.power_type == "slow_ball":
                    # 减慢所有球的速度
                    for ball in self.balls:
                        ball.speed_multiplier = 0.7
                elif power_up.power_type == "fast_ball":
                    # 加快所有球的速度
                    for ball in self.balls:
                        ball.speed_multiplier = 1.5
                   
                self.power_ups.remove(power_up)
            elif not power_up.active:
                self.power_ups.remove(power_up)
               
        # 更新粒子效果
        for particle in self.particles[:]:
            if particle.update():
                self.particles.remove(particle)
               
        # 检查是否过关
        if len(self.bricks) == 0:
            self.level += 1
            self.balls = [Ball()]
            self.paddle.reset_power()
            self.create_bricks()
            level_up_sound.play()
           
            if self.level > 5:  # 5关
                self.game_won = True
               
    def draw(self):
        # 绘制渐变背景
        for y in range(HEIGHT):
            # 从深蓝到黑色的渐变
            color_value = int(255 * (1 - y / HEIGHT * 0.7))
            pygame.draw.line(screen, (color_value//4, color_value//4, color_value//2), (0, y), (WIDTH, y))
       
        # 绘制星星背景
        for i in range(100):
            x = (i * 123) % WIDTH
            y = (i * 67) % HEIGHT
            brightness = (i * 13) % 155 + 100
            size = (i % 3) + 1
            pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), size)
       
        # 绘制挡板
        self.paddle.draw()
       
        # 绘制球
        for ball in self.balls:
            ball.draw()
           
        # 绘制砖块
        for brick in self.bricks:
            brick.draw()
           
        # 绘制道具
        for power_up in self.power_ups:
            power_up.draw()
           
        # 绘制粒子效果
        for particle in self.particles:
            particle.draw(screen)
           
        # 绘制UI背景
        pygame.draw.rect(screen, (30, 30, 60, 180), (0, 0, WIDTH, 40))
        pygame.draw.line(screen, CYAN, (0, 40), (WIDTH, 40), 2)
       
        # 绘制分数和生命值
        font = pygame.font.SysFont("simhei", 24, bold=True)
        score_text = font.render(f"分数: {self.score}", True, WHITE)
        lives_text = font.render(f"生命: {self.lives}", True, WHITE)
        level_text = font.render(f"关卡: {self.level}", True, WHITE)
       
        screen.blit(score_text, (20, 10))
        screen.blit(lives_text, (WIDTH - 120, 10))
        screen.blit(level_text, (WIDTH // 2 - 50, 10))
       
        # 绘制连击
        if self.combo >= 3:
            combo_font = pygame.font.SysFont("simhei", 28, bold=True)
            combo_text = combo_font.render(f"{self.combo} 连击!", True, YELLOW)
            screen.blit(combo_text, (WIDTH // 2 - combo_text.get_width()//2, HEIGHT - 40))
       
        # 绘制游戏结束或胜利信息
        if self.game_over or self.game_won:
            # 半透明覆盖层
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
           
            font_large = pygame.font.SysFont("simhei", 72, bold=True)
            font_medium = pygame.font.SysFont("simhei", 36)
            font_small = pygame.font.SysFont("simhei", 24)
           
            if self.game_over:
                title_text = font_large.render("游戏结束!", True, RED)
                score_text = font_medium.render(f"最终分数: {self.score}", True, YELLOW)
                restart_text = font_small.render("按R键重新开始 或 按ESC返回主菜单", True, WHITE)
            else:
                title_text = font_large.render("恭喜通关!", True, GREEN)
                score_text = font_medium.render(f"最终分数: {self.score}", True, YELLOW)
                restart_text = font_small.render("按R键重新开始 或 按ESC返回主菜单", True, WHITE)
               
            screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, HEIGHT//2 - 80))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 60))

# 开始菜单类
class StartMenu:
    def __init__(self):
        self.selected_option = 0
        self.options = ["开始游戏", "游戏说明", "退出游戏"]
        self.title_font = pygame.font.SysFont("simhei", 72, bold=True)
        self.option_font = pygame.font.SysFont("simhei", 36)
        self.desc_font = pygame.font.SysFont("simhei", 20)
        self.show_instructions = False
        self.ball_x = WIDTH // 2
        self.ball_y = HEIGHT // 2
        self.ball_dx = 5
        self.ball_dy = 5
       
    def update(self):
        # 更新菜单中的球动画
        self.ball_x += self.ball_dx
        self.ball_y += self.ball_dy
       
        if self.ball_x <= 20 or self.ball_x >= WIDTH - 20:
            self.ball_dx = -self.ball_dx
        if self.ball_y <= 100 or self.ball_y >= HEIGHT - 20:
            self.ball_dy = -self.ball_dy
       
    def draw(self):
        # 绘制渐变背景
        for y in range(HEIGHT):
            # 从深蓝到黑色的渐变
            color_value = int(255 * (1 - y / HEIGHT * 0.7))
            pygame.draw.line(screen, (color_value//4, color_value//4, color_value//2), (0, y), (WIDTH, y))
       
        # 绘制星星背景
        for i in range(100):
            x = (i * 123) % WIDTH
            y = (i * 67) % HEIGHT
            brightness = (i * 13) % 155 + 100
            size = (i % 3) + 1
            pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), size)
       
        # 绘制菜单中的球
        pygame.draw.circle(screen, RED, (int(self.ball_x), int(self.ball_y)), 15)
        pygame.draw.circle(screen, WHITE, (int(self.ball_x - 5), int(self.ball_y - 5)), 5)
       
        # 绘制标题
        title_text = self.title_font.render("弹弹砖块破坏者", True, CYAN)
        screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, 100))
       
        # 绘制选项或说明
        if not self.show_instructions:
            for i, option in enumerate(self.options):
                color = YELLOW if i == self.selected_option else WHITE
                option_text = self.option_font.render(option, True, color)
                screen.blit(option_text, (WIDTH//2 - option_text.get_width()//2, 250 + i*60))
               
            # 绘制操作提示
            hint_font = pygame.font.SysFont("simhei", 18)
            hint_text = hint_font.render("使用 ↑↓ 键选择，回车确认", True, GRAY)
            screen.blit(hint_text, (WIDTH//2 - hint_text.get_width()//2, HEIGHT - 50))
        else:
            # 绘制游戏说明
            instructions = [
                "游戏说明:",
                "- 使用左右方向键移动挡板",
                "- 反弹球来破坏所有砖块",
                "- 收集道具获得特殊能力",
                "- 掉落所有球将失去一条生命",
                "- 通过所有5个关卡获胜",
                "",
                "道具说明:",
                "绿色: 加长挡板  红色: 缩短挡板",
                "青色: 加速挡板  黄色: 粘性挡板",
                "橙色: 额外球    紫色: 减速球",
                "粉色: 加速球",
                "",
                "特殊机制:",
                "- 连续击碎砖块可获得连击奖励",
                "- 特殊砖块(带白点)必定掉落道具",
                "- 粘性挡板可以粘住球，按空格释放",
                "",
                "按ESC返回主菜单"
            ]
           
            for i, line in enumerate(instructions):
                color = YELLOW if i == 0 or i == 7 or i == 14 else WHITE
                desc_text = self.desc_font.render(line, True, color)
                screen.blit(desc_text, (WIDTH//2 - desc_text.get_width()//2, 150 + i*25))
       
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if not self.show_instructions:
                if event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.options)
                elif event.key == pygame.K_RETURN:
                    if self.selected_option == 0:  # 开始游戏
                        return "start_game"
                    elif self.selected_option == 1:  # 游戏说明
                        self.show_instructions = True
                    elif self.selected_option == 2:  # 退出游戏
                        return "quit"
            else:
                if event.key == pygame.K_ESCAPE:
                    self.show_instructions = False
        return "menu"

# 主游戏循环
def main():
    game = None
    menu = StartMenu()
    current_screen = "menu"
    running = True
   
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
               
            if current_screen == "menu":
                result = menu.handle_input(event)
                if result == "start_game":
                    game = Game()
                    current_screen = "game"
                elif result == "quit":
                    running = False
            elif current_screen == "game":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and (game.game_over or game.game_won):
                        game = Game()
                    if event.key == pygame.K_ESCAPE:
                        current_screen = "menu"
                    if event.key == pygame.K_SPACE:
                        # 释放粘在挡板上的球
                        for ball in game.balls:
                            ball.release()
                   
        # 获取按键状态
        keys = pygame.key.get_pressed()
        if current_screen == "game" and not game.game_over and not game.game_won:
            if keys[pygame.K_LEFT]:
                game.paddle.move("left")
            if keys[pygame.K_RIGHT]:
                game.paddle.move("right")
           
            # 更新游戏状态
            game.update()
        elif current_screen == "menu":
            menu.update()
           
        # 绘制当前屏幕
        if current_screen == "menu":
            menu.draw()
        elif current_screen == "game":
            game.draw()
       
        pygame.display.flip()
        clock.tick(FPS)
       
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()