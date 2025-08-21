import random
import tkinter as tk2
from tkinter import simpledialog
import turtle
import matplotlib.pyplot as plt

# left is short, right is long (2x)

skipToEnd = False

def skipToEndHandler(width=400,height=400):
    global skipToEnd
    skipToEnd = True

def distance(x1,x2,y1,y2):
    return ((x1-x2)**2+(y1-y2)**2)**0.5

# y is the top y-coordinate (-50,75)
def turtleSetup(y):

    screen = turtle.Screen()
    btn = tk2.Button(screen._root, text="Skip to End", command=skipToEndHandler)
    btn.pack(side="bottom")
    
    antShape = (
    (10, 0),     # head tip (right)
    (7, 3),      # top head
    (4, 5),      # upper thorax
    (0, 3),      # upper body
    (-3, 6),     # top leg
    (-5, 3),     # rear top
    (-6, 0),     # rear center
    (-5, -3),    # rear bottom
    (-3, -6),    # bottom leg
    (0, -3),     # lower body
    (4, -5),     # lower thorax
    (7, -3),     # bottom head
    (10, 0)      # close shape
)
    turtle.register_shape("ant", antShape)

    # draw food/target
    d = turtle.Turtle()
    d.speed(6)
    d.shape("ant")
    d.up()
    d.goto(200,-50)
    d.down()
    d.color('red')
    d.circle(50)

    # go to start
    d.up()
    d.goto(-50,y)

    # draw obstacle
    d.color('black')
    d.down()
    d.forward(100)
    d.right(90)
    d.forward(150)
    d.right(90)
    d.forward(100)
    d.right(90)
    d.forward(150)
    d.right(90)

    # draw paths
    d.up()
    d.goto(-200,0)
    d.stamp()
    leftLen = takeLeftPath(d,6,y)
    d.showturtle()
    rightLen = takeRightPath(d,6,y)

    d.hideturtle()

    return leftLen,rightLen

def takeLeftPath(t,sp,y):
    t.hideturtle()
    t.shape("ant")
    t.speed(sp)
    t.up()
    t.goto(-200,0)
    t.showturtle()

    coord = y+50
    t.down()
    t.goto(0,coord)
    t.goto(200,0)

    t.hideturtle()

    return distance(-200,0,0,coord) + distance(0,200,coord,0)

def returnLeftPath(t,sp,y):
    t.hideturtle()
    t.shape("ant")
    t.speed(sp)
    t.up()
    t.goto(200,0)
    t.showturtle()

    coord = y+50
    t.down()
    t.goto(0,coord)
    t.goto(-200,0)

    t.hideturtle()

    return distance(-200,0,0,coord) + distance(0,200,coord,0)

def takeRightPath(t,sp,y):
    t.hideturtle()
    t.shape("ant")
    t.speed(sp)
    t.up()
    t.goto(-200,0)
    t.showturtle()

    coord = y-150-100 if y < 50 else y-150-50
    t.down()
    t.goto(0,coord)
    t.goto(200,0)

    t.hideturtle()

    return distance(-200,0,0,coord) + distance(0,200,coord,0)

def returnRightPath(t,sp,y):
    t.hideturtle()
    t.shape("ant")
    t.speed(sp)
    t.up()
    t.goto(200,0)
    t.showturtle()

    coord = y-150-100 if y < 50 else y-150-50
    t.down()
    t.goto(0,coord)
    t.goto(-200,0)

    t.hideturtle()

    return distance(-200,0,0,coord) + distance(0,200,coord,0)

def decay(init,r):
    return init*(1-r)

def pickPath(leftPath,rightPath,noise):
    if leftPath == 0 and rightPath == 0:           # starter random case
        path = 'left' if random.random() < 0.5 else 'right'
    else:
        pherTotal = leftPath+rightPath 
        probLeft = leftPath/pherTotal
        probLeft = max(0, min(1,probLeft+random.uniform(-noise,noise)))   # normalization btw 0 and 1
        path = 'left' if random.random() < probLeft else 'right'
    return path

def timestepSim(obsCoord,evapRate,noise,colonySize,speed):
    global skipToEnd
    skipToEnd = False
    leftLen,rightLen = turtleSetup(obsCoord)
    leftTime = int((leftLen - 400) // 16.1) + 1
    rightTime = int((rightLen - 400) // 16.1) + 1
    departQueue = {}
    returnQueue = {}
    leftPath = rightPath = 0
    leftCount = rightCount = 0
    leftHistory = []
    rightHistory = []
    pherStrength = 10
    time = 0
    ongoing = True

    while ongoing:

        leftPath = decay(leftPath,evapRate)
        rightPath = decay(rightPath,evapRate)

        if time < colonySize: # send out a new ant
            path = pickPath(leftPath,rightPath,noise)
            if path == 'left': key = time + leftTime
            else: key = time + rightTime
            val = departQueue.get(key, [])
            val.append(path)
            departQueue[key] = val

        if time in departQueue:
            arrivers = departQueue.pop(time)
            for ant in arrivers:
                if ant == 'left':
                    leftCount += 1
                    leftPath += pherStrength
                    if not skipToEnd:
                        l = turtle.Turtle()
                        l.hideturtle()
                        l.width(1+0.02*leftCount)
                        takeLeftPath(l,speed,obsCoord)
                else:
                    rightCount += 1
                    rightPath += pherStrength
                    if not skipToEnd:
                        r = turtle.Turtle()
                        r.hideturtle()
                        r.width(1+0.02*rightCount)
                        takeRightPath(r,speed,obsCoord)

                returnPath = pickPath(leftPath,rightPath,noise)
                if returnPath == 'left': key = time + leftTime
                else: key = time + rightTime
                val = returnQueue.get(key, [])
                val.append(returnPath)
                returnQueue[key] = val

        if time in returnQueue:
            returners = returnQueue.pop(time)
            for ant in returners:
                if ant == 'left':
                    leftCount += 1
                    leftPath += pherStrength
                    if not skipToEnd:
                        l = turtle.Turtle()
                        l.hideturtle()
                        l.width(1+0.03*leftCount)
                        returnLeftPath(l,speed,obsCoord)
                else:
                    rightCount += 1
                    rightPath += pherStrength
                    if not skipToEnd:
                        r = turtle.Turtle()
                        r.hideturtle()
                        r.width(1+0.03*rightCount)
                        returnRightPath(r,speed,obsCoord)

        leftHistory.append(leftCount)
        rightHistory.append(rightCount)
        time += 1
        if time >= colonySize and departQueue == {} and returnQueue == {}:
            ongoing = False

    print(f"{leftCount} ants took the left path, {rightCount} ants took the right path.")
    plotAntPaths(leftHistory, rightHistory, colonySize)
    return (leftCount,rightCount)

def plotAntPaths(leftHistory, rightHistory, colonySize):
    x = list(range(len(leftHistory)))  # 0 to colonySize*2
    y = list(range(len(rightHistory)))
    plt.plot(x, leftHistory, label='Left Path', color='green')
    plt.plot(y, rightHistory, label='Right Path', color='orange')
    plt.xlabel("Number of Ants That Have Traveled")
    plt.ylabel("Cumulative Ants Choosing Path")
    plt.title("Ant Path Preference Over Time")
    plt.legend()
    plt.grid(True)
    plt.show()

# start sim on button click

def defaultButtonClick():
    obsCoord = 0
    evapRate = 0.1
    colonySize = 100
    noise = 0.25
    speed = 8
    root.destroy()
    timestepSim(obsCoord,evapRate,noise,colonySize,speed)

def customButtonClick():
    obsCoord,evapRate,noise,colonySize,speed = getInput()
    root.destroy()
    timestepSim(obsCoord,evapRate,noise,colonySize,speed)

def getInput():
    obsCoord = simpledialog.askinteger("Input", "Enter obstacle position between -50 (bottom of sceen) to 75 (top of screen):")
    colonySize = simpledialog.askinteger("Input", "Enter colony size:")
    evapRate = simpledialog.askfloat("Input", "Enter evaporation rate (0–1):")
    noise = simpledialog.askfloat("Input", "Enter noise level (0–1):")
    speed = simpledialog.askinteger("Input","Enter simulation speed (0-10):")
    return (obsCoord,evapRate,noise,colonySize,speed)

root = tk2.Tk()
button1 = tk2.Button(root, text="Start sim with default parameters", command=defaultButtonClick)
button2 = tk2.Button(root, text="Start sim with custom parameters", command=customButtonClick)
button1.pack()
button2.pack()

root.mainloop()
