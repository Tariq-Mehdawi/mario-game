
# نستدعي مكتبات اللعبة
import pygame
from pygame.locals import *
import pickle  # لحفظ بيانات المراحل داخل الذاكرة

# -------------------------------
# المرحلة 1: إنشاء المراحل الأربعة
# -------------------------------
def create_all_levels():
    all_levels = {
        1: [[0 for _ in range(20)] for _ in range(14)],
        2: [[0 for _ in range(20)] for _ in range(14)],
        3: [[0 for _ in range(20)] for _ in range(14)],
        4: [[0 for _ in range(20)] for _ in range(14)],
    }

    # Level 1
    for x in range(20):
        all_levels[1][12][x] = 1
        all_levels[1][13][x] = 2
    all_levels[1][11][5] = 7
    all_levels[1][10][7] = 7
    all_levels[1][11][4] = 2
    all_levels[1][12][2] = 6
    all_levels[1][8][5] = 4
    all_levels[1][11][16] = 3
    all_levels[1][11][18] = 8

    # Level 2
    for x in range(20):
        if x % 2 == 0:
            all_levels[2][12][x] = 1
            all_levels[2][13][x] = 2
    all_levels[2][11][3] = 2
    all_levels[2][10][4] = 2
    all_levels[2][9][5] = 7
    all_levels[2][8][6] = 7
    all_levels[2][7][7] = 4
    all_levels[2][13][1] = 6
    all_levels[2][11][17] = 3
    all_levels[2][11][19] = 8

    # Level 3
    for x in range(20):
        all_levels[3][12][x] = 1
        all_levels[3][13][x] = 2
    all_levels[3][11][2] = 6
    all_levels[3][11][4] = 6
    all_levels[3][11][6] = 6
    all_levels[3][10][3] = 2
    all_levels[3][9][5] = 7
    all_levels[3][8][7] = 4
    all_levels[3][11][16] = 3
    all_levels[3][11][18] = 8

    # Level 4 – فيها فقط أول لافا
    for x in range(20):
        all_levels[4][12][x] = 1
        all_levels[4][13][x] = 2
    all_levels[4][11][5] = 2
    all_levels[4][10][6] = 2
    all_levels[4][9][7] = 2
    all_levels[4][8][8] = 7
    all_levels[4][7][9] = 7
    all_levels[4][11][14] = 6  # فقط أول لافا
    all_levels[4][11][17] = 3
    all_levels[4][11][19] = 8

    return all_levels

all_level_data = create_all_levels()

# -------------------------------
# المرحلة 2: إعداد Pygame والصوت
# -------------------------------
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

# تحميل وتشغيل الموسيقى الخلفية
pygame.mixer.music.load('music.wav')
pygame.mixer.music.play(-1, 0.0, 5000)

# تحميل الأصوات
coin_fx = pygame.mixer.Sound('img_coin.wav')
jump_fx = pygame.mixer.Sound('img_jump.wav')
game_over_fx = pygame.mixer.Sound('img_game_over.wav')

# -------------------------------
# المرحلة 3: إعداد الشاشة والنافذة
# -------------------------------
screen_width = 1000
screen_height = 700
tile_size = 50
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Super Mario')

# شعار اللعبة
icon = pygame.image.load('super-mario.png')
pygame.display.set_icon(icon)

# ألوان وخطوط
white = (255, 255, 255)
blue = (0, 0, 255)
font = pygame.font.SysFont('Bauhaus 93', 70)
font_score = pygame.font.SysFont('Bauhaus 93', 30)

# متغيرات اللعبة
clock = pygame.time.Clock()
fps = 60
game_over = 0
main_menu = True
level = 1
max_levels = 4
score = 0
win = False

# تحميل الصور الثابتة
bg_img = pygame.image.load('sky.png')
sun_img = pygame.image.load('sun.png')
start_img = pygame.image.load('start_btn.png')
exit_img = pygame.image.load('exit_btn.png')
restart_img = pygame.image.load('restart_btn.png')
# -------------------------------
# المرحلة 4: المجموعات (Groups)
# -------------------------------
# هاي مجموعات بتجمع الكائنات المتحركة عشان نرسمها مرة وحدة
blob_group = pygame.sprite.Group()
platform_group = pygame.sprite.Group()
lava_group = pygame.sprite.Group()
coin_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()

# دالة لعرض نص على الشاشة (نستخدمها في Game Over و YOU WON!)
def draw_text(text, font, color, x, y):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))


# -------------------------------
# كلاس الزر Button (لزر Start, Exit, Restart)
# -------------------------------
class Button():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y))
        self.clicked = False

    def draw(self):
        action = False
        pos = pygame.mouse.get_pos()  # نجيب موقع الماوس
        if self.rect.collidepoint(pos):  # إذا الماوس فوق الزر
            if pygame.mouse.get_pressed()[0] == 1 and not self.clicked:
                action = True
                self.clicked = True
        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False
        screen.blit(self.image, self.rect)
        return action


# -------------------------------
# كلاس اللاعب (ماريو)
# -------------------------------
class Player():
    def __init__(self, x, y):
        self.reset(x, y)

    def update(self, game_over):
        dx = dy = 0
        walk_cooldown = 5
        col_thresh = 20  # الحساسية للتصادم

        if game_over == 0:
            key = pygame.key.get_pressed()
            if key[K_SPACE] and not self.jumped and not self.in_air:
                jump_fx.play()  # تشغيل صوت القفز
                self.vel_y = -15
                self.jumped = True
            if not key[K_SPACE]:
                self.jumped = False
            if key[K_LEFT]:
                dx -= 5
                self.counter += 1
                self.direction = -1
            if key[K_RIGHT]:
                dx += 5
                self.counter += 1
                self.direction = 1
            if not key[K_LEFT] and not key[K_RIGHT]:
                self.counter = 0
                self.index = 0
                self.image = self.images_right[self.index] if self.direction == 1 else self.images_left[self.index]

            if self.counter > walk_cooldown:
                self.counter = 0
                self.index = (self.index + 1) % len(self.images_right)
                self.image = self.images_right[self.index] if self.direction == 1 else self.images_left[self.index]

            # الجاذبية
            self.vel_y += 1
            self.vel_y = min(self.vel_y, 10)
            dy += self.vel_y

            # التصادم مع الأرض
            self.in_air = True
            for tile in world.tile_list:
                if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0
                if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                    if self.vel_y < 0:
                        dy = tile[1].bottom - self.rect.top
                        self.vel_y = 0
                    else:
                        dy = tile[1].top - self.rect.bottom
                        self.vel_y = 0
                        self.in_air = False

            # إذا خبط عدو أو حمم
            if pygame.sprite.spritecollide(self, blob_group, False) or pygame.sprite.spritecollide(self, lava_group, False):
                game_over_fx.play()
                game_over = -1

            # إذا وصل للباب
            if pygame.sprite.spritecollide(self, exit_group, False):
                game_over = 1

            # ✅ إذا سقط من الشاشة يموت
            if self.rect.top > screen_height:
                game_over_fx.play()
                game_over = -1

            # المنصات المتحركة
            for platform in platform_group:
                if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0
                if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                    if abs((self.rect.top + dy) - platform.rect.bottom) < col_thresh:
                        self.vel_y = 0
                        dy = platform.rect.bottom - self.rect.top
                    elif abs((self.rect.bottom + dy) - platform.rect.top) < col_thresh:
                        self.rect.bottom = platform.rect.top - 1
                        self.in_air = False
                        dy = 0
                    if platform.move_x:
                        self.rect.x += platform.move_direction

            # تحديث موقع اللاعب
            self.rect.x += dx
            self.rect.y += dy

        screen.blit(self.image, self.rect)
        return game_over

    def reset(self, x, y):
        self.images_right = []
        self.images_left = []
        self.index = self.counter = 0
        for num in range(1, 5):
            img = pygame.image.load(f'guy{num}.png')
            img = pygame.transform.scale(img, (40, 80))
            self.images_right.append(img)
            self.images_left.append(pygame.transform.flip(img, True, False))
        self.image = self.images_right[self.index]
        self.rect = self.image.get_rect(topleft=(x, y))
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.vel_y = 0
        self.jumped = False
        self.direction = 0
        self.in_air = True
# -------------------------------
# كلاس البيئة (World) يبني الأرض حسب المصفوفة
# -------------------------------
class World():
    def __init__(self, data):
        self.tile_list = []
        dirt_img = pygame.image.load('dirt.png')
        grass_img = pygame.image.load('grass.png')

        for row_index, row in enumerate(data):
            for col_index, tile in enumerate(row):
                x = col_index * tile_size
                y = row_index * tile_size
                if tile == 1:
                    img = pygame.transform.scale(dirt_img, (tile_size, tile_size))
                    self.tile_list.append((img, img.get_rect(topleft=(x, y))))
                elif tile == 2:
                    img = pygame.transform.scale(grass_img, (tile_size, tile_size))
                    self.tile_list.append((img, img.get_rect(topleft=(x, y))))
                elif tile == 3:
                    blob_group.add(Enemy(x, y + 15))
                elif tile == 4:
                    platform_group.add(Platform(x, y, 1, 0))
                elif tile == 5:
                    platform_group.add(Platform(x, y, 0, 1))
                elif tile == 6:
                    lava_group.add(Lava(x, y + tile_size // 2))
                elif tile == 7:
                    coin_group.add(Coin(x + tile_size // 2, y + tile_size // 2))
                elif tile == 8:
                    exit_group.add(Exit(x, y - tile_size // 2))

    def draw(self):
        for tile in self.tile_list:
            screen.blit(tile[0], tile[1])


# -------------------------------
# كائنات اللعبة
# -------------------------------

# كائن العدو (الوحش الأحمر)
class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load('blob.png')
        self.rect = self.image.get_rect(topleft=(x, y))
        self.move_direction = 1
        self.move_counter = 0

    def update(self):
        self.rect.x += self.move_direction
        self.move_counter += 1
        if abs(self.move_counter) > 50:
            self.move_direction *= -1
            self.move_counter *= -1


# كائن المنصة المتحركة
class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, move_x, move_y):
        super().__init__()
        img = pygame.image.load('super-mario.png')
        self.image = pygame.transform.scale(img, (tile_size, tile_size // 2))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.move_direction = 1
        self.move_counter = 0
        self.move_x = move_x
        self.move_y = move_y

    def update(self):
        self.rect.x += self.move_direction * self.move_x
        self.rect.y += self.move_direction * self.move_y
        self.move_counter += 1
        if abs(self.move_counter) > 50:
            self.move_direction *= -1
            self.move_counter *= -1


# كائن الحمم (Lava)
class Lava(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        img = pygame.image.load('lava.png')
        self.image = pygame.transform.scale(img, (tile_size, tile_size // 2))
        self.rect = self.image.get_rect(topleft=(x, y))


# كائن العملة
class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        img = pygame.image.load('coin.png')
        self.image = pygame.transform.scale(img, (tile_size // 2, tile_size // 2))
        self.rect = self.image.get_rect(center=(x, y))


# كائن الباب (الخروج)
class Exit(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        img = pygame.image.load('exit_btn.png')
        self.image = pygame.transform.scale(img, (tile_size, int(tile_size * 1.5)))
        self.rect = self.image.get_rect(topleft=(x, y))
# -------------------------------
# دالة لإعادة ضبط المرحلة
# -------------------------------
def reset_level(level):
    player.reset(50, 300)
    blob_group.empty()
    platform_group.empty()
    coin_group.empty()
    lava_group.empty()
    exit_group.empty()
    return World(all_level_data[level])


# نجهز اللاعب والمستوى
player = Player(50, 300)
world = reset_level(level)

# نجهز الأزرار
restart_button = Button(screen_width // 2 - 50, screen_height // 2 + 100, restart_img)
start_button = Button(screen_width // 2 - 350, screen_height // 2, start_img)
exit_button = Button(screen_width // 2 + 150, screen_height // 2, exit_img)

# -------------------------------
# الحلقة الرئيسية للعبة 🎮
# -------------------------------
run = True
while run:
    clock.tick(fps)
    screen.blit(bg_img, (0, 0))
    screen.blit(sun_img, (100, 100))

    if main_menu:
        if exit_button.draw():
            run = False
        if start_button.draw():
            main_menu = False

    elif win:
        draw_text('🎉 YOU WON! 🎉', font, blue, screen_width // 2 - 200, screen_height // 2 - 50)
        if restart_button.draw():
            level = 1
            score = 0
            world = reset_level(level)
            game_over = 0
            win = False

    else:
        world.draw()

        if game_over == 0:
            blob_group.update()
            platform_group.update()

            # إذا أخذ عملة
            if pygame.sprite.spritecollide(player, coin_group, True):
                coin_fx.play()
                score += 1

            draw_text('X ' + str(score), font_score, white, tile_size - 10, 10)

        # نرسم كل الكائنات
        blob_group.draw(screen)
        platform_group.draw(screen)
        lava_group.draw(screen)
        coin_group.draw(screen)
        exit_group.draw(screen)

        # تحديث اللاعب
        game_over = player.update(game_over)

        if game_over == -1:
            if restart_button.draw():
                world = reset_level(level)
                game_over = 0
                score = 0

        if game_over == 1:
            level += 1
            if level <= max_levels:
                world = reset_level(level)
                game_over = 0
            else:
                win = True

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    pygame.display.update()

pygame.quit()
