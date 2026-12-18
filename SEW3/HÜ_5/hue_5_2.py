import turtle 

def draw_v(t, size, angle, level):
    # Basisfall: Level 0 -> gerade Linie zeichnen
    if level == 0:
        t.forward(size)
        return

    draw_v(t, size / 3, angle, level - 1)   # 1. Stück geradeaus
    t.left(angle / 2)                        # rauf
    draw_v(t, size / 3, angle, level - 1)   # 2. Stück
    t.right(angle)                           # runter
    draw_v(t, size / 3, angle, level - 1)   # 3. Stück
    t.left(angle / 2)                        # wieder geradeaus
    draw_v(t, size / 3, angle, level - 1)   # 4. Stück



    

screen = turtle.Screen()
t = turtle.Turtle()
t.speed(0)

t.penup()
t.goto(-200, 0)
t.pendown()

draw_v(t, 120, 120, 3)

screen.mainloop()
