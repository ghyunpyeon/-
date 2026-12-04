import turtle
import random
import os

# --- 1. 기본 설정 (부드러운 화면 갱신 적용) ---
wn = turtle.Screen()
wn.title("배고픈 거북이 - 서바이벌 모드 (HP, 특수먹기, 탄막)")
wn.bgcolor("lightgreen")
wn.setup(width=600, height=600)
wn.tracer(0) # 화면 업데이트를 수동으로 바꿔서 렉을 없앰

# 게임 상태 변수
score = 0
time_left = 60
hp = 3
game_running = True

# --- 2. 캐릭터, 먹이, UI 설정 ---
player = turtle.Turtle()
player.shape("turtle")
player.color("blue")
player.penup()

food = turtle.Turtle()
food.shape("circle")
food.color("red")
food.penup()
food_value = 10 # 기본 10점

pen = turtle.Turtle()
pen.speed(0)
pen.color("black")
pen.penup()
pen.hideturtle()
pen.goto(0, 260)

# --- 3. 날아오는 장애물 무리 만들기 ---
obstacles = []
for _ in range(10): # 10개의 장애물
    obs = turtle.Turtle()
    obs.shape("triangle")
    obs.color("black")
    obs.penup()
    obstacles.append(obs)

# 장애물을 화면 밖 랜덤한 위치에서 플레이어 쪽으로 날려보내는 함수
def reset_obstacle(obs):
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top":
        obs.goto(random.randint(-300, 300), 320)
    elif side == "bottom":
        obs.goto(random.randint(-300, 300), -320)
    elif side == "left":
        obs.goto(-320, random.randint(-300, 300))
    else:
        obs.goto(320, random.randint(-300, 300))
    
    # 플레이어가 있는 방향을 바라보고 날아가게 설정
    obs.setheading(obs.towards(player) + random.randint(-20, 20))

# 시작할 때 모든 장애물 배치
for obs in obstacles:
    reset_obstacle(obs)

# --- 4. 먹이 리스폰 및 기록 저장 ---
def spawn_food():
    global food_value
    x = random.randint(-280, 280)
    y = random.randint(-280, 240)
    food.goto(x, y)
    
    # 30% 확률로 2배(20점)짜리 노란색 먹이 등장
    if random.random() < 0.3:
        food.color("yellow")
        food_value = 20
    else:
        food.color("red")
        food_value = 10

def save_and_show_records(final_score):
    record_file = "score_record.txt"
    records = []
    if os.path.exists(record_file):
        f = open(record_file, 'r')
        records = f.readlines()
        f.close()
    
    records.append(f"{final_score}점\n")
    if len(records) > 5:
        records = records[-5:]
        
    f = open(record_file, 'w')
    f.writelines(records)
    f.close()

    pen.goto(0, 0)
    pen.write("게임 오버!\n\n[최근 5라운드 기록]", align="center", font=("맑은 고딕", 20, "bold"))
    y_pos = -50
    for i, rec in enumerate(records):
        pen.goto(0, y_pos)
        pen.write(f"{i+1}번째: {rec.strip()}", align="center", font=("맑은 고딕", 15, "normal"))
        y_pos -= 30

# --- 5. 메인 게임 루프 (핵심 구동부) ---
def update_screen_text():
    pen.clear()
    if game_running:
        pen.write(f"HP: {'♥'*hp}  |  점수: {score}  |  남은 시간: {time_left}초", align="center", font=("맑은 고딕", 14, "bold"))

def game_loop():
    global score, hp, game_running
    
    if not game_running:
        wn.update()
        return

    # 1. 장애물 이동 및 충돌 체크
    for obs in obstacles:
        obs.forward(12) # 날아오는 속도
        
        # 화면 밖으로 나가면 다시 장전
        if obs.xcor() > 330 or obs.xcor() < -330 or obs.ycor() > 330 or obs.ycor() < -330:
            reset_obstacle(obs)
            
        # 플레이어와 충돌 시
        if player.distance(obs) < 20:
            hp -= 1
            reset_obstacle(obs) # 맞은 총알은 리셋
            update_screen_text()
            if hp <= 0:
                game_running = False
                pen.clear()
                save_and_show_records(score)

    # 2. 먹이 충돌 체크
    if player.distance(food) < 20:
        score += food_value
        spawn_food()
        update_screen_text()

    wn.update() # 바뀐 화면을 한 번에 그려줌 (렉 방지)
    
    # 0.05초마다 계속 게임 루프 반복 (애니메이션 효과)
    if game_running:
        wn.ontimer(game_loop, 50)

def countdown():
    global time_left, game_running
    if game_running and time_left > 0:
        time_left -= 1
        update_screen_text()
        wn.ontimer(countdown, 1000)
    elif time_left <= 0:
        game_running = False
        pen.clear()
        save_and_show_records(score)

# --- 6. 조작 설정 ---
move_speed = 30 # 부드러운 움직임을 위해 이동 폭 조정

def go_up(): player.setheading(90); player.forward(move_speed)
def go_down(): player.setheading(270); player.forward(move_speed)
def go_left(): player.setheading(180); player.forward(move_speed)
def go_right(): player.setheading(0); player.forward(move_speed)

wn.listen()
wn.onkeypress(go_up, "Up")
wn.onkeypress(go_down, "Down")
wn.onkeypress(go_left, "Left")
wn.onkeypress(go_right, "Right")

# 게임 시작
spawn_food()
update_screen_text()
countdown()
game_loop()

wn.mainloop()
