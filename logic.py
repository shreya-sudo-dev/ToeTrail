import random
import heapq

class GameLogic:
    def __init__(self):
        self.macro_size = 9

        self.board = [[[[' ' for _ in range(3)] for _ in range(3)]
                        for _ in range(self.macro_size)] for _ in range(self.macro_size)]

        self.active_macro = None
        self.path_history = []

        self.goal_macro = (4,4)

        self.game_over = False
        self.winner = None

        self.current_turn = 'X'
        self.phase = "DEPLOYMENT"

        # NEW FEATURES
        self.mode = "PVE"   # PVE or PVP
        self.reward = 0
        self.difficulty = "MEDIUM"


    def is_corner(self,r,c):
        return (r,c) in [(0,0),(0,8),(8,0),(8,8)]


    def set_start_position(self,r,c):

        if self.is_corner(r,c):
            self.active_macro = (r,c)

            self.path_history = [((r,c),(0,180,255))]

            self.phase = "BATTLE"

            return True

        return False


    def get_a_star_move(self,start,goal):

        neighbors=[(-1,-1),(-1,1),(1,-1),(1,1),(0,1),(0,-1),(1,0),(-1,0)]

        oheap=[]
        heapq.heappush(oheap,(0,start))

        came_from={}
        g_score={start:0}

        while oheap:

            current=heapq.heappop(oheap)[1]

            if current==goal:

                path=[]

                while current in came_from:
                    path.append(current)
                    current=came_from[current]

                return path[-1] if path else start


            for dx,dy in neighbors:

                nxt=(current[0]+dx,current[1]+dy)

                if 0<=nxt[0]<9 and 0<=nxt[1]<9:

                    temp_g=g_score[current]+1

                    if temp_g<g_score.get(nxt,float('inf')):

                        came_from[nxt]=current
                        g_score[nxt]=temp_g

                        h = max(abs(nxt[0]-goal[0]), abs(nxt[1]-goal[1]))

                        heapq.heappush(oheap,(temp_g+h,nxt))

        return start


    def move_macro(self,direction,symbol):

        r,c=self.active_macro
        tr,tc=r,c

        color=(0,180,255) if symbol=='X' else (200,50,50)

        if direction=="HORIZONTAL":
            tc=(c+1) if c<4 else (c-1)

        elif direction=="VERTICAL":
            tr=(r+1) if r<4 else (r-1)

        elif direction=="DIAGONAL":
            tr,tc=self.get_a_star_move((r,c),self.goal_macro)

        self.active_macro=(max(0,min(8,tr)),max(0,min(8,tc)))

        if self.active_macro == self.goal_macro:

            self.game_over = True

            if symbol == 'X':
                self.winner = "PLAYER 1"
            else:
                if self.mode == "PVE":
                    self.winner = "AI"
                else:
                    self.winner = "PLAYER 2"


        self.path_history.append((self.active_macro,color))

        steps=len(self.path_history)

        self.reward=max(0,100-steps*5)


    # Core TIC-TAC-TOE Logic
    def check_micro_win(self,mr,mc,p):

        b=self.board[mr][mc]

        for i in range(3):

            if b[i][0]==b[i][1]==b[i][2]==p:
                return "HORIZONTAL"

            if b[0][i]==b[1][i]==b[2][i]==p:
                return "VERTICAL"

        if b[0][0]==b[1][1]==b[2][2]==p or b[0][2]==b[1][1]==b[2][0]==p:

            return "DIAGONAL"

        return None


    def is_micro_tie(self,mr,mc):

        for row in self.board[mr][mc]:

            if ' ' in row:
                return False

        return True


    def reset_micro_board(self,mr,mc):

        self.board[mr][mc]=[[' ' for _ in range(3)] for _ in range(3)]

    def minimax(self, b, is_maximizing):

        # Check terminal states
        if self.check_micro_win_state(b, 'O'):
            return 1
        if self.check_micro_win_state(b, 'X'):
            return -1

        if all(b[i][j] != ' ' for i in range(3) for j in range(3)):
            return 0

        if is_maximizing:
            best = -float('inf')

            for i in range(3):
                for j in range(3):
                    if b[i][j] == ' ':
                        b[i][j] = 'O'
                        score = self.minimax(b, False)
                        b[i][j] = ' '
                        best = max(best, score)

            return best

        else:
            best = float('inf')

            for i in range(3):
                for j in range(3):
                    if b[i][j] == ' ':
                        b[i][j] = 'X'
                        score = self.minimax(b, True)
                        b[i][j] = ' '
                        best = min(best, score)

            return best

    def check_micro_win_state(self, b, p):
        for i in range(3):
            if b[i][0] == b[i][1] == b[i][2] == p:
                return True
            if b[0][i] == b[1][i] == b[2][i] == p:
                return True

        if b[0][0] == b[1][1] == b[2][2] == p:
            return True
        if b[0][2] == b[1][1] == b[2][0] == p:
            return True
        return False


    def ai_move(self):
        mr, mc = self.active_macro
        b = self.board[mr][mc]

        def find_move(player):
            for i in range(3):
                for j in range(3):
                    if b[i][j] == ' ':
                        b[i][j] = player
                        if self.check_micro_win(mr, mc, player):
                            b[i][j] = ' '
                            return (i, j)
                        b[i][j] = ' '
            return None

        empty = [(i,j) for i in range(3) for j in range(3) if b[i][j] == ' ']

        move = None

        if self.difficulty == "EASY":
            move = random.choice(empty) if empty else None

        elif self.difficulty == "MEDIUM":
            move = find_move('O') or random.choice(empty)

        elif self.difficulty == "HARD":
            best_score = -float('inf')
            move = None

            for i in range(3):
                for j in range(3):
                    if b[i][j] == ' ':

                        b[i][j] = 'O'
                        score = self.minimax(b, False)
                        b[i][j] = ' '

                        if score > best_score:
                            best_score = score
                            move = (i, j)

        if move:
            self.board[mr][mc][move[0]][move[1]] = 'O'
            return True

        return False