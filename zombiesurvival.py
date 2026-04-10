import pygame
import random
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie Survival - Project Game Pbo")
clock = pygame.time.Clock()

# LOAD
bg = pygame.transform.scale(pygame.image.load("assets/bg.png"), (WIDTH, HEIGHT))
font = pygame.font.Font("assets/determination.ttf", 30)
endfont = pygame.font.Font("assets/endfont.ttf", 25)
big_font = pygame.font.Font("assets/font.ttf", 75)

# SOUND
heal_s = pygame.mixer.Sound("sounds/heal.wav")
boom_s = pygame.mixer.Sound("sounds/boom.wav")
hit_s = pygame.mixer.Sound("sounds/hit.wav")
gameover_s = pygame.mixer.Sound("sounds/gameover.wav")

giant_s = pygame.mixer.Sound("sounds/giant.wav")
normal_s = pygame.mixer.Sound("sounds/normal.wav")
small_s = pygame.mixer.Sound("sounds/small.wav")

# PLAYER
class Player:
    def __init__(self,x,y):
        self.x,self.y=x,y
        self.size=40
        self.speed=5
        self.hp=100
        self.max_hp=100

        def load(name):
            sheet = pygame.image.load(name).convert_alpha()
            total_frames = 6
            fw = sheet.get_width() // total_frames
            fh = sheet.get_height()

            frames = []
            for i in range(total_frames):
                frame = sheet.subsurface((i*fw,0,fw,fh))
                frame = pygame.transform.scale(frame,(self.size,self.size))
                frames.append(frame)
            return frames

        self.anim={
            "down":load("assets/Character_down_run.png"),
            "up":load("assets/Character_up_run.png"),
            "right":load("assets/Character_side_run.png"),
            "left":load("assets/Character_side_left_run.png")
        }

        self.dir="down"
        self.frame=0

    def move(self,keys):
        moving=False

        if keys[pygame.K_a]:
            self.x -= self.speed
            self.dir="left"
            moving=True

        if keys[pygame.K_d]:
            self.x += self.speed
            self.dir="right"
            moving=True

        if keys[pygame.K_w]:
            self.y -= self.speed
            self.dir="up"
            moving=True

        if keys[pygame.K_s]:
            self.y += self.speed
            self.dir="down"
            moving=True

        if self.x < 0: self.x = 0
        if self.x > WIDTH-self.size: self.x = WIDTH-self.size
        if self.y < 0: self.y = 0
        if self.y > HEIGHT-self.size: self.y = HEIGHT-self.size

        if moving:
            self.frame += 0.2
            if self.frame >= 6:
                self.frame = 0
        else:
            self.frame = 0

    def draw(self):
        screen.blit(self.anim[self.dir][int(self.frame)], (self.x,self.y))

# ZOMBIE
class Zombie:
    def __init__(self,x,y,speed,size,damage,sound,prefix):
        self.x,self.y=x,y
        self.speed=speed
        self.size=size
        self.damage=damage
        self.sound=sound

        def load(name):
            sheet = pygame.image.load(name).convert_alpha()

            if "zombie_small" in name:
                total = 4 if "attack" in name else 6
            elif "zombie_axe" in name:
                total = 7 if "attack" in name else 8
            elif "zombie_big" in name:
                total = 8
            else:
                total = 6

            fw = sheet.get_width() // total
            fh = sheet.get_height()

            frames=[]
            for i in range(total):
                f = sheet.subsurface((i*fw,0,fw,fh))
                f = pygame.transform.scale(f,(self.size,self.size))
                frames.append(f)
            return frames

        self.anim={
            "run":{
                "down":load(f"assets/{prefix}_down.png"),
                "up":load(f"assets/{prefix}_up.png"),
                "right":load(f"assets/{prefix}_side.png"),
                "left":load(f"assets/{prefix}_side_left.png")
            },
            "atk":{
                "down":load(f"assets/{prefix}_down_attack.png"),
                "up":load(f"assets/{prefix}_up_attack.png"),
                "right":load(f"assets/{prefix}_side_attack.png"),
                "left":load(f"assets/{prefix}_side_left_attack.png")
            }
        }

        self.dir="down"
        self.frame=0
        self.state="run"
        self.atk_timer=0

    def update(self,player,diff):
        dx = player.x - self.x
        dy = player.y - self.y

        if abs(dx) > abs(dy):
            if dx > 0: self.dir="right"
            else: self.dir="left"
        else:
            if dy > 0: self.dir="down"
            else: self.dir="up"

        dist = abs(dx) + abs(dy)

        if dist > 40:
            self.state="run"

            spd = self.speed + diff
            if spd > player.speed - 1:
                spd = player.speed - 1

            if dx > 0: self.x += spd
            elif dx < 0: self.x -= spd

            if dy > 0: self.y += spd
            elif dy < 0: self.y -= spd

        else:
            self.state="atk"
            if self.atk_timer <= 0:
                self.atk_timer = 20

        if dist < 150:
            if random.random() < 0.02:
                self.sound.play()

        if self.atk_timer > 0:
            self.atk_timer -= 1
            if self.atk_timer == 10:
                player.hp -= self.damage
                hit_s.play()

        self.frame += 0.2
        frames = self.anim[self.state][self.dir]
        if self.frame >= len(frames):
            self.frame = 0

    def draw(self):
        screen.blit(self.anim[self.state][self.dir][int(self.frame)], (self.x,self.y))

    def stop(self):
        self.sound.stop()

# TYPES
class GiantZombie(Zombie):
    def __init__(self,x,y):
        super().__init__(x,y,1.2,60,3,giant_s,"zombie_big")

class AxeZombie(Zombie):
    def __init__(self,x,y):
        super().__init__(x,y,2.2,40,2,normal_s,"zombie_axe")

class SmallZombie(Zombie):
    def __init__(self,x,y):
        super().__init__(x,y,3.8,25,1,small_s,"zombie_small")

# ITEM
class Heal:
    def __init__(self,x,y):
        self.x,self.y=x,y
        self.img=pygame.transform.scale(pygame.image.load("assets/heal.png"),(30,30))
    def draw(self):
        screen.blit(self.img,(self.x,self.y))
    def use(self,p):
        p.hp += 10
        if p.hp > p.max_hp:
            p.hp = p.max_hp
        heal_s.play()

class Boom:
    def __init__(self,x,y):
        self.x,self.y=x,y
        self.img=pygame.transform.scale(pygame.image.load("assets/boom.png"),(30,30))
    def draw(self):
        screen.blit(self.img,(self.x,self.y))

    def use(self,p,z,e):
        boom_s.play()

        for n in range(25):
            vx = random.randint(-3,3)
            vy = random.randint(-3,3)
            life = random.randint(20,35)
            e.append([p.x,p.y,vx,vy,life])

        newz = []
        for zz in z:
            dx = p.x - zz.x
            dy = p.y - zz.y
            dist = abs(dx) + abs(dy)

            if dist > 200:
                newz.append(zz)

        z[:] = newz

# GAME
def collide(a,b):
    if a.x + 30 < b.x: return False
    if a.x > b.x + 30: return False
    if a.y + 30 < b.y: return False
    if a.y > b.y + 30: return False
    return True

def game():
    p=Player(400,300)
    z=[]
    i=[]
    e=[]

    st=0
    it=0
    score=0
    diff=0

    while True:
        clock.tick(60)
        screen.blit(bg,(0,0))

        for ev in pygame.event.get():
            if ev.type==pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys=pygame.key.get_pressed()
        p.move(keys)
        diff += 0.001

        st += 1
        if st > 60:
            r = random.randint(0,2)
            if r == 0:
                z.append(GiantZombie(random.randint(0,800),random.randint(0,600)))
            elif r == 1:
                z.append(AxeZombie(random.randint(0,800),random.randint(0,600)))
            else:
                z.append(SmallZombie(random.randint(0,800),random.randint(0,600)))
            st = 0

        it += 1
        if it > 300:
            r = random.randint(0,1)
            if r == 0:
                i.append(Heal(random.randint(0,800),random.randint(0,600)))
            else:
                i.append(Boom(random.randint(0,800),random.randint(0,600)))
            it = 0

        for zz in z:
            zz.update(p,diff)

        for ii in i[:]:
            if collide(p,ii):
                if isinstance(ii,Boom):
                    ii.use(p,z,e)
                else:
                    ii.use(p)
                i.remove(ii)

        p.draw()

        for zz in z:
            zz.draw()

        for ii in i:
            ii.draw()

        for ef in e[:]:
            ef[0] = ef[0] + ef[2]
            ef[1] = ef[1] + ef[3]
            ef[4] = ef[4] - 1

            pygame.draw.circle(screen,(120,120,120),(int(ef[0]),int(ef[1])),5)

            if ef[4] <= 0:
                e.remove(ef)

        score += 1
        screen.blit(font.render("HP:"+str(p.hp)+" Score:"+str(score),True,(255,255,255)),(10,10))

        pygame.display.update()

        if p.hp <= 0:
            for zz in z:
                zz.stop()
            pygame.mixer.stop()
            gameover_s.play()
            pygame.time.delay(1500)
            return score

def game_over(s):
    while True:
        screen.blit(bg,(0,0))

        title = big_font.render("YOU ARE DEAD",True,(255,0,0))
        score_text = font.render("SCORE: "+str(s),True,(255,255,255))
        info = endfont.render("Press R to Restart or Esc to Quit..",True,(255,200,0))

        screen.blit(title,(WIDTH//2-200, HEIGHT//2-60))
        screen.blit(score_text,(WIDTH//2-100, HEIGHT//2))
        screen.blit(info,(WIDTH//2-200, HEIGHT//2+40))

        pygame.display.update()

        for ev in pygame.event.get():
            if ev.type==pygame.QUIT:
                pygame.quit()
                sys.exit()
            if ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_r:
                    return
                if ev.key==pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

while True:
    game_over(game())