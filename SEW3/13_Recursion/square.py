import turtle
import math

def draw(t, seite, tiefe):
    if tiefe == 0:          # Abbruchbedingung
        return
    # Quadrat zeichnen
    for i in range(4):
        t.forward(seite)
        t.left(90)
    # zur Seitenmitte gehen und um 45° drehen
    t.forward(seite / 2)
    t.left(45)
    # nächste Ebene: kleineres, gedrehtes Quadrat
    draw(t, seite / math.sqrt(2), tiefe - 1)

t = turtle.Turtle()
t.speed(0)
t.penup()
t.goto(-200, -200)   # links unten starten
t.pendown()

draw(t, 400, 9)
t.hideturtle()
turtle.done()