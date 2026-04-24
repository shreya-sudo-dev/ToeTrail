import pygame, math, random
from logic import GameLogic

COLORS = {
    "BG": (15,15,18),
    "GRID_BASE": (30,30,35),
    "GRID_ACTIVE": (0,150,255),
    "X_COLOR": (255,90,90),
    "O_COLOR": (90,255,160),
    "HUD_PANEL": (25,25,30),
    "CORE": (255,40,40),
    "TEXT": (220,220,220),
    "BTN": (45,45,50),
    "SLIDER_BG": (40,40,45),
    "MINIMAP_BG": (10,10,12,200),
    "OVERLAY": (0,0,0,180)
}

class NeonVectorRunner:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode((800,800))
        pygame.display.set_caption("NEON VECTOR // A* ELITE")

        self.logic = GameLogic()

        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("Inter",24,bold=True)
        self.big_font = pygame.font.SysFont("Inter",64,bold=True)

        self.zoom = 0.5
        self.target_zoom = self.zoom

        self.cam_x = 100
        self.cam_y = 100
        self.target_cam = [100,100]

        self.world_size = 9*240


        self.mm_size = 150
        self.mm_rect = pygame.Rect(15,620,self.mm_size,self.mm_size)
        self.v_slider_rect = pygame.Rect(785, 40, 15, 745)
        self.h_slider_rect = pygame.Rect(0, 785, 785, 15)
        self.dragging_v = False
        self.dragging_h = False
        self.game_state = "MENU"

        self.tie_message_timer = 0
        self.particles = []

        pygame.mixer.init()
        self.place_sound = pygame.mixer.Sound("sounds/place.mp3")
        self.win_sound = pygame.mixer.Sound("sounds/win2.mp3")

        self.menu_play = pygame.Rect(300,340,200,40)
        self.menu_quit = pygame.Rect(300,400,200,40)


        self.btn_pve = pygame.Rect(120, 5, 80, 30)

        self.btn_pvp = pygame.Rect(
            self.btn_pve.right + 10, 5, 80, 30
        )

        self.btn_restart = pygame.Rect(
            self.btn_pvp.right + 10, 5, 90, 30
        )

        self.btn_easy = pygame.Rect(
            self.btn_restart.right + 10, 5, 70, 30
        )

        self.btn_medium = pygame.Rect(
            self.btn_easy.right + 10, 5, 70, 30
        )

        self.btn_hard = pygame.Rect(
            self.btn_medium.right + 10, 5, 70, 30
        )

        self.btn_in = pygame.Rect(
            self.btn_hard.right + 15, 5, 35, 30
        )

        self.btn_out = pygame.Rect(
            self.btn_in.right + 5, 5, 35, 30
        )

        self.btn_home = pygame.Rect(
            self.btn_out.right + 10, 5, 70, 30
        )

    def draw_path(self,ch_sz):

        if len(self.logic.path_history) < 2:
            return

        for i in range(len(self.logic.path_history)-1):

            (r1,c1),_ = self.logic.path_history[i]
            (r2,c2),color = self.logic.path_history[i+1]

            p1 = (c1*ch_sz+ch_sz/2+self.cam_x,
                  r1*ch_sz+ch_sz/2+self.cam_y)

            p2 = (c2*ch_sz+ch_sz/2+self.cam_x,
                  r2*ch_sz+ch_sz/2+self.cam_y)

            line_thickness = int(4 * self.zoom)

            pygame.draw.line(self.screen, color, p1, p2, line_thickness + 4)

            pygame.draw.line(self.screen, color, p1, p2, line_thickness)

            pygame.draw.circle(
                self.screen,
                color,
                (int(p2[0]), int(p2[1])),
                int(10 * self.zoom)
            )

    def draw_particles(self):

        for p in self.particles:

            pygame.draw.circle(
                self.screen,
                (255,200,80),
                (int(p[0]), int(p[1])),
                3
            )

            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 1

        self.particles = [p for p in self.particles if p[4] > 0]


    def draw_minimap(self):

        mm = pygame.Surface((self.mm_size,self.mm_size),pygame.SRCALPHA)
        mm.fill(COLORS["MINIMAP_BG"])

        cell = self.mm_size/9

        if len(self.logic.path_history) >= 2:

            for i in range(len(self.logic.path_history)-1):

                (r1,c1),_ = self.logic.path_history[i]
                (r2,c2),color = self.logic.path_history[i+1]

                pygame.draw.line(
                    mm,color,
                    (c1*cell+cell/2,r1*cell+cell/2),
                    (c2*cell+cell/2,r2*cell+cell/2),2
                )

        if self.logic.active_macro:

            mr,mc = self.logic.active_macro

            pygame.draw.rect(
                mm,
                COLORS["GRID_ACTIVE"],
                (mc*cell,mr*cell,cell,cell),1
            )

        self.screen.blit(mm,self.mm_rect.topleft)

        pygame.draw.rect(self.screen,COLORS["GRID_BASE"],self.mm_rect,1)

    def draw_ui(self):

        pygame.draw.rect(self.screen,COLORS["HUD_PANEL"],(0,0,800,40))

        status = self.logic.phase if not self.logic.game_over else "TERMINAL HALT"

        self.screen.blit(self.font.render(status,True,COLORS["TEXT"]),(15,12))

        pygame.draw.rect(self.screen,(120,120,140),(785,200,15,80))
        pygame.draw.rect(self.screen,(120,120,140),(200,785,80,15))
        
        for b,txt in [

            (self.btn_in,"+"),
            (self.btn_out,"-"),
            (self.btn_pve,"PvsAI"),
            (self.btn_pvp,"PvsP"),
            (self.btn_restart,"RESTART")

        ]:

            pygame.draw.rect(self.screen,COLORS["BTN"],b,border_radius=4)

            self.screen.blit(
                self.font.render(txt,True,COLORS["TEXT"]),
                (b.x+8,b.y+7)
            )

        for b, txt in [
            (self.btn_easy,"EASY"),
            (self.btn_medium,"MED"),
            (self.btn_hard,"HARD")
        ]:

            pygame.draw.rect(self.screen,COLORS["BTN"],b,border_radius=4)

            text = self.font.render(txt,True,COLORS["TEXT"])

            self.screen.blit(
                text,
                (b.x + b.width/2 - text.get_width()/2,
                b.y + b.height/2 - text.get_height()/2)
            )

    def draw_victory(self):

        if not self.logic.game_over:
            return

        overlay = pygame.Surface((800,800), pygame.SRCALPHA)
        overlay.fill((0,0,0,200))
        self.screen.blit(overlay,(0,0))

        title = self.big_font.render(
            f"{self.logic.winner} SECURED CORE",
            True,
            (0,170,255)
        )

        glow = self.big_font.render(
            f"{self.logic.winner} SECURED CORE",
            True,
            (0,80,160)
        )

        self.screen.blit(glow,(400-glow.get_width()//2+3,350+3))
        self.screen.blit(title,(400-title.get_width()//2,350))

        reward = self.font.render(
            f"REWARD : {self.logic.reward}",
            True,
            (255,210,80)
        )

        steps = self.font.render(
            f"STEPS : {len(self.logic.path_history)}",
            True,
            (200,200,200)
        )

        self.screen.blit(reward,(400-reward.get_width()//2,420))
        self.screen.blit(steps,(400-steps.get_width()//2,450))

        hint = self.font.render(
            "PRESS RESTART TO PLAY AGAIN",
            True,
            (140,140,150)
        )

        self.screen.blit(hint,(400-hint.get_width()//2,490))

    def draw_tie_message(self):

        if pygame.time.get_ticks() - self.tie_message_timer < 800:

            text = self.font.render("TIE - BOARD RESET", True, (255,200,50))

            bg = pygame.Surface((text.get_width()+20, text.get_height()+10))
            bg.fill((30,30,40))

            x = 400 - bg.get_width()//2
            y = 100

            self.screen.blit(bg,(x,y))
            self.screen.blit(text,(x+10,y+5))


    def draw_menu(self):

        self.screen.fill((15,15,18))

        for i in range(0,800,40):
            pygame.draw.line(self.screen,(25,25,30),(i,0),(i,800),1)
            pygame.draw.line(self.screen,(25,25,30),(0,i),(800,i),1)

        title = self.big_font.render("NEON VECTOR", True, (0,200,255))
        glow = self.big_font.render("NEON VECTOR", True, (0,90,160))

        subtitle = self.font.render("A* Tactical Grid Warfare",True,(120,120,140))

        self.screen.blit(glow,(400-glow.get_width()//2+4,200+4))
        self.screen.blit(title,(400-title.get_width()//2,200))
        self.screen.blit(subtitle,(400-subtitle.get_width()//2,260))

        pygame.draw.rect(self.screen,(40,40,50),self.menu_play,border_radius=6)
        pygame.draw.rect(self.screen,(40,40,50),self.menu_quit,border_radius=6)
        play = self.font.render("PLAY", True, (220,220,220))
        quit_btn = self.font.render("QUIT", True, (220,220,220))

        self.screen.blit(
            play,
            (self.menu_play.centerx-play.get_width()/2,
            self.menu_play.centery-play.get_height()/2)
        )
        self.screen.blit(
            quit_btn,
            (self.menu_quit.centerx-quit_btn.get_width()/2,
            self.menu_quit.centery-quit_btn.get_height()/2)
        )
            

    def run(self):

        while True:

            self.cam_x += (self.target_cam[0]-self.cam_x)*0.1
            self.cam_y += (self.target_cam[1]-self.cam_y)*0.1
            self.zoom += (self.target_zoom-self.zoom)*0.1

            if self.game_state == "MENU":

                self.draw_menu()

                for event in pygame.event.get():

                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return

                    if event.type == pygame.KEYDOWN:

                        if event.key == pygame.K_p:
                            self.game_state = "GAME"

                        if event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            return

                    if event.type == pygame.MOUSEBUTTONDOWN:

                        if self.menu_play.collidepoint(event.pos):
                            self.game_state = "GAME"

                        if self.menu_quit.collidepoint(event.pos):
                            pygame.quit()
                            return

                pygame.display.flip()
                continue


            if self.logic.mode=="PVE" and self.logic.phase=="BATTLE" and not self.logic.game_over and self.logic.current_turn=='O':

                pygame.time.delay(400)

                mr,mc = self.logic.active_macro

                if self.logic.ai_move():

                    win = self.logic.check_micro_win(mr, mc, 'O')

                    if win:
                        self.win_sound.play()

                        self.logic.move_macro(win, 'O')
                        self.logic.reset_micro_board(*self.logic.active_macro)

                    elif self.logic.is_micro_tie(mr, mc):

                        self.logic.reset_micro_board(mr, mc)
                        self.tie_message_timer = pygame.time.get_ticks()

                    self.logic.current_turn='X'

            for event in pygame.event.get():

                if event.type==pygame.QUIT:
                    return

                if event.type==pygame.MOUSEBUTTONDOWN:

                    if self.btn_in.collidepoint(event.pos):
                        self.target_zoom=min(2.0,self.target_zoom+0.1)

                    elif self.btn_out.collidepoint(event.pos):
                        self.target_zoom=max(0.1,self.target_zoom-0.1)

                    elif self.btn_pve.collidepoint(event.pos):
                        self.logic.mode="PVE"

                    elif self.btn_pvp.collidepoint(event.pos):
                        self.logic.mode="PVP"

                    elif self.btn_restart.collidepoint(event.pos):
                        self.logic=GameLogic()

                    elif self.mm_rect.collidepoint(event.pos):

                        mx = event.pos[0]-self.mm_rect.x
                        my = event.pos[1]-self.mm_rect.y

                        self.target_cam = [

                            400-(mx/self.mm_size*self.world_size*self.zoom),
                            400-(my/self.mm_size*self.world_size*self.zoom)

                        ]

                    elif self.btn_easy.collidepoint(event.pos):
                        self.logic.difficulty = "EASY"

                    elif self.btn_medium.collidepoint(event.pos):
                        self.logic.difficulty = "MEDIUM"

                    elif self.btn_hard.collidepoint(event.pos):
                        self.logic.difficulty = "HARD"

                    elif event.button==1 and not self.logic.game_over:

                        wx=(event.pos[0]-self.cam_x)/self.zoom
                        wy=(event.pos[1]-self.cam_y)/self.zoom

                        m_col=int(wx//240)
                        m_row=int(wy//240)

                        if 0<=m_row<9 and 0<=m_col<9:

                            if self.logic.phase=="DEPLOYMENT":

                                self.logic.set_start_position(m_row,m_col)

                            elif (m_row,m_col)==self.logic.active_macro:

                                rx=int((wx%240)//80)
                                ry=int((wy%240)//80)

                                if self.logic.board[m_row][m_col][ry][rx] == ' ':

                                    player = self.logic.current_turn

                                    self.logic.board[m_row][m_col][ry][rx] = player
                                    self.place_sound.play()
                                    cx = sx + rx * cl_sz + cl_sz/2
                                    cy = sy + ry * cl_sz + cl_sz/2

                                    for i in range(10):
                                        self.particles.append([
                                            cx, cy,
                                            random.uniform(-2,2),
                                            random.uniform(-2,2),
                                            20
                                        ])
                                    
                                    win=self.logic.check_micro_win(m_row,m_col,player)

                                    if win:
                                        self.win_sound.play()
                                        self.logic.move_macro(win,player)
                                        self.logic.reset_micro_board(*self.logic.active_macro)

                                    elif self.logic.is_micro_tie(m_row, m_col):

                                        self.logic.reset_micro_board(m_row, m_col)
                                        self.tie_message_timer = pygame.time.get_ticks()

                                    if self.logic.current_turn == 'X':
                                        self.logic.current_turn = 'O'
                                    else:
                                        self.logic.current_turn = 'X'

                if event.type==pygame.MOUSEMOTION and pygame.mouse.get_pressed()[2]:

                    self.target_cam[0]+=event.rel[0]
                    self.target_cam[1]+=event.rel[1]

                if event.type == pygame.MOUSEBUTTONDOWN:

                    if self.v_slider_rect.collidepoint(event.pos):
                        self.dragging_v = True

                    if self.h_slider_rect.collidepoint(event.pos):
                        self.dragging_h = True


                if event.type == pygame.MOUSEBUTTONUP:

                    self.dragging_v = False
                    self.dragging_h = False


                if event.type == pygame.MOUSEMOTION:

                    if self.dragging_v:
                        self.target_cam[1] += event.rel[1]

                    if self.dragging_h:
                        self.target_cam[0] += event.rel[0]

            self.screen.fill(COLORS["BG"])

            ch_sz = 240*self.zoom
            cl_sz = 80*self.zoom

            self.draw_path(ch_sz)

            for mr in range(9):

                for mc in range(9):

                    sx = mc*ch_sz+self.cam_x
                    sy = mr*ch_sz+self.cam_y

                    if -ch_sz<sx<800 and -ch_sz<sy<800:

                        color = COLORS["GRID_ACTIVE"] if (mr,mc)==self.logic.active_macro else COLORS["GRID_BASE"]

                        pygame.draw.rect(self.screen,color,(sx,sy,ch_sz,ch_sz),1)

                        if mr==4 and mc==4:

                            pulse=math.sin(pygame.time.get_ticks()*0.005)*5

                            pygame.draw.rect(

                                self.screen,
                                COLORS["CORE"],
                                (sx+cl_sz+pulse,sy+cl_sz+pulse,
                                cl_sz-pulse*2,cl_sz-pulse*2),2
                            )

                        for r in range(3):
                            for c in range(3):

                                char=self.logic.board[mr][mc][r][c]

                                if char!=' ':

                                    cx=sx+c*cl_sz+cl_sz/2
                                    cy=sy+r*cl_sz+cl_sz/2

                                    col=COLORS["X_COLOR"] if char=='X' else COLORS["O_COLOR"]

                                    if char=='X':

                                        pygame.draw.line(self.screen,col,(cx-10*self.zoom,cy-10*self.zoom),(cx+10*self.zoom,cy+10*self.zoom),2)
                                        pygame.draw.line(self.screen,col,(cx+10*self.zoom,cy-10*self.zoom),(cx-10*self.zoom,cy+10*self.zoom),2)

                                    else:

                                        pygame.draw.circle(self.screen,col,(int(cx),int(cy)),int(10*self.zoom),2)

            self.draw_ui()
            self.draw_minimap()
            self.draw_victory()
            self.draw_particles()
            self.draw_tie_message()

            pygame.display.flip()

            self.clock.tick(60)

