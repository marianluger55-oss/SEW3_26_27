import turtle


def draw_side(t, size, level):
    if level == 0:
        t.forward(size)
        return
    draw_side(t, size / 3, level - 1)   # _
    t.left(60)
    draw_side(t, size / 3, level - 1)   # /
    t.right(120)
    draw_side(t, size / 3, level - 1)   # \
    t.left(60)
    draw_side(t, size / 3, level - 1)   # _


def draw_snowflake(t, size, level):
    for _ in range(3):
        draw_side(t, size, level)
        t.right(120)


screen = turtle.Screen()
t = turtle.Turtle()
t.speed(0)

t.penup()
t.goto(-150, 100)    # links oben starten, damit die Flocke mittig ist
t.pendown()

draw_snowflake(t, 300, 3)

screen.mainloop()  # Damit das Fenster offen bleibt, bis es geschlossen wird
