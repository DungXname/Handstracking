import pygame, sys, random
import time  ### NEW ###
from pygame.locals import *

from video import threadVideo

WINDOWWIDTH = 400
WINDOWHEIGHT = 600

BIRDWIDTH = 30
BIRDHEIGHT = 30
G = 0.3
SPEEDFLY = -4
BIRDIMG = pygame.image.load('img/bird.png')

COLUMNWIDTH = 60
COLUMNHEIGHT = 500
BLANK = 300
DISTANCE = 300
COLUMNSPEED = 1
COLUMNIMG = pygame.image.load('img/column.png')

BACKGROUND = pygame.image.load('img/background.png')

pygame.init()
FPS = 24
fpsClock = pygame.time.Clock()

DISPLAYSURF = pygame.display.set_mode((WINDOWWIDTH, WINDOWHEIGHT))
pygame.display.set_caption('Flappy Bird')

class Bird():
    def __init__(self):
        self.width = BIRDWIDTH
        self.height = BIRDHEIGHT
        self.x = (WINDOWWIDTH - self.width)/2
        self.y = (WINDOWHEIGHT- self.height)/2
        self.speed = 0
        self.suface = BIRDIMG

    def draw(self):
        DISPLAYSURF.blit(self.suface, (int(self.x), int(self.y)))
    
    def update(self, mouseClick):
        self.y += self.speed + 0.5*G
        self.speed += G
        if mouseClick == True:
            self.speed = SPEEDFLY

class Columns():
    def __init__(self):
        self.width = COLUMNWIDTH
        self.height = COLUMNHEIGHT
        self.blank = BLANK
        self.distance = DISTANCE
        self.speed = COLUMNSPEED
        self.surface = COLUMNIMG
        self.ls = []
        for i in range(3):
            x = WINDOWWIDTH + i*self.distance
            y = random.randrange(60, WINDOWHEIGHT - self.blank - 60, 20)
            self.ls.append([x, y])
        
    def draw(self):
        for i in range(3):
            DISPLAYSURF.blit(self.surface, (self.ls[i][0], self.ls[i][1] - self.height))
            DISPLAYSURF.blit(self.surface, (self.ls[i][0], self.ls[i][1] + self.blank))
    
    def update(self):
        for i in range(3):
            self.ls[i][0] -= self.speed
        
        if self.ls[0][0] < -self.width:
            self.ls.pop(0)
            x = self.ls[1][0] + self.distance
            y = random.randrange(60, WINDOWHEIGHT - self.blank - 60, 10)
            self.ls.append([x, y])

def rectCollision(rect1, rect2):
    if rect1[0] <= rect2[0]+rect2[2] and rect2[0] <= rect1[0]+rect1[2] and rect1[1] <= rect2[1]+rect2[3] and rect2[1] <= rect1[1]+rect1[3]:
        return True
    return False

def isGameOver(bird, columns):
    for i in range(3):
        rectBird = [bird.x, bird.y, bird.width, bird.height]
        rectColumn1 = [columns.ls[i][0], columns.ls[i][1] - columns.height, columns.width, columns.height]
        rectColumn2 = [columns.ls[i][0], columns.ls[i][1] + columns.blank, columns.width, columns.height]
        if rectCollision(rectBird, rectColumn1) == True or rectCollision(rectBird, rectColumn2) == True:
            return True
    if bird.y + bird.height < 0 or bird.y + bird.height > WINDOWHEIGHT:
        return True
    return False

class Score():
    def __init__(self):
        self.score = 0
        self.addScore = True
    
    def draw(self):
        font = pygame.font.SysFont('consolas', 40)
        scoreSuface = font.render(str(self.score), True, (0, 0, 0))
        textSize = scoreSuface.get_size()
        DISPLAYSURF.blit(scoreSuface, (int((WINDOWWIDTH - textSize[0])/2), 100))
    
    def update(self, bird, columns):
        collision = False
        for i in range(3):
            rectColumn = [columns.ls[i][0] + columns.width, columns.ls[i][1], 1, columns.blank]
            rectBird = [bird.x, bird.y, bird.width, bird.height]
            if rectCollision(rectBird, rectColumn) == True:
                collision = True
                break
        if collision == True:
            if self.addScore == True:
                self.score += 1
            self.addScore = False
        else:
            self.addScore = True

def gameStart(bird):
    bird.__init__()

    font = pygame.font.SysFont('consolas', 60)
    headingSuface = font.render('FLAPPY BIRD', True, (255, 255, 255))
    headingSize = headingSuface.get_size()
    
    font = pygame.font.SysFont('consolas', 20)
    commentSuface = font.render('Click to start', True, (0, 0, 0))
    commentSize = commentSuface.get_size()
    
    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == MOUSEBUTTONDOWN:
                return

        DISPLAYSURF.blit(BACKGROUND, (0, 0))
        bird.draw()
        DISPLAYSURF.blit(headingSuface, (int((WINDOWWIDTH - headingSize[0])/2), 100))
        DISPLAYSURF.blit(commentSuface, (int((WINDOWWIDTH - commentSize[0])/2), 500))

        pygame.display.update()
        fpsClock.tick(FPS)

def gamePlay(bird, columns, score, xyz):
    bird.__init__()
    bird.speed = SPEEDFLY
    columns.__init__()
    score.__init__()
    player_flaps = []  ### NEW ###
    correct_flaps = 0  ### NEW ###
    false_flaps = 0    ### NEW ###
    missed_flaps = 0   ### NEW ###
    start_time = time.time() ### NEW ###
    while True:
        mouseClick = False
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == MOUSEBUTTONDOWN:
                mouseClick = True
                player_flaps.append(time.time() - start_time) ### NEW ###
        if xyz.dist < 0.1:
            mouseClick = True
        print(xyz.dist)
        DISPLAYSURF.blit(BACKGROUND, (0, 0))
        columns.draw()
        columns.update()
        bird.draw()
        bird.update(mouseClick)
        score.draw()
        score.update(bird, columns)

        if isGameOver(bird, columns) == True:
            return

        pygame.display.update()
        fpsClock.tick(FPS)
        # Tính toán độ chính xác ### NEW ###
        tolerance = 0.2  # Khoảng thời gian cho phép giữa 2 lần vỗ cánh
        hand_index = 0
        player_index = 0
        while hand_index < len(xyz.hand_flaps) and player_index < len(player_flaps):
            if abs(xyz.hand_flaps[hand_index] - player_flaps[player_index]) < tolerance:
                correct_flaps += 1
                hand_index += 1
                player_index += 1
            elif xyz.hand_flaps[hand_index] < player_flaps[player_index]:
                false_flaps += 1
                hand_index += 1
            else:
                missed_flaps += 1
                player_index += 1
        false_flaps += len(xyz.hand_flaps) - hand_index
        missed_flaps += len(player_flaps) - player_index

        accuracy = 0 if (correct_flaps + false_flaps) == 0 else correct_flaps / (correct_flaps + false_flaps)
        sensitivity = 0 if (correct_flaps + missed_flaps) == 0 else correct_flaps / (correct_flaps + missed_flaps)
        print(f"Correct: {correct_flaps}, False: {false_flaps}, Missed: {missed_flaps}")  # Gỡ lỗi
        print(f"Accuracy: {accuracy:.2f}, Sensitivity: {sensitivity:.2f}")  # Gỡ lỗi
        print(f"Hand Flaps: {xyz.hand_flaps}")
        print(f"Player Flaps: {player_flaps}")
        # Hiển thị độ chính xác ### NEW ###
        font = pygame.font.SysFont('consolas', 20)
        accuracy_surface = font.render(f'Accuracy: {accuracy:.2f}', True, (0, 0, 0))
        DISPLAYSURF.blit(accuracy_surface, (10, 10))
        sensitivity_surface = font.render(f'Sensitivity: {sensitivity:.2f}', True, (0, 0, 0))
        DISPLAYSURF.blit(sensitivity_surface, (10, 30))


def gameOver(bird, columns, score):
    font = pygame.font.SysFont('consolas', 60)
    headingSuface = font.render('GAMEOVER', True, (255, 0, 0))
    headingSize = headingSuface.get_size()
    
    font = pygame.font.SysFont('consolas', 20)
    commentSuface = font.render('Press "space" to replay', True, (0, 0, 0))
    commentSize = commentSuface.get_size()

    font = pygame.font.SysFont('consolas', 30)
    scoreSuface = font.render('Score: ' + str(score.score), True, (0, 0, 0))
    scoreSize = scoreSuface.get_size()

    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                if event.key == K_SPACE:
                    return
        
        DISPLAYSURF.blit(BACKGROUND, (0, 0))
        columns.draw()
        bird.draw()
        DISPLAYSURF.blit(headingSuface, (int((WINDOWWIDTH - headingSize[0])/2), 100))
        DISPLAYSURF.blit(commentSuface, (int((WINDOWWIDTH - commentSize[0])/2), 500))
        DISPLAYSURF.blit(scoreSuface, (int((WINDOWWIDTH - scoreSize[0])/2), 160))

        pygame.display.update()
        fpsClock.tick(FPS)
    
def main():
    bird = Bird()
    columns = Columns()
    score = Score()
    xyz = threadVideo()
    xyz.start()
    
    while True:
        
        gameStart(bird)
        gamePlay(bird, columns, score, xyz)
        gameOver(bird, columns, score)

if __name__ == '__main__':
    main()