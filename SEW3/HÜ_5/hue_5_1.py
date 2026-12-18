import turtle

def draw_v(t, size, angle, level):
    # Basisfall: Level 0 -> nichts zeichnen
    if level == 0:
        return

    # linker Arm
    t.left(angle / 2)
    t.forward(size)
    draw_v(t, size / 2, angle, level - 1)   # kleines V an der linken Spitze
    t.backward(size)

    # rechter Arm
    t.right(angle)
    t.forward(size)
    draw_v(t, size / 2, angle, level - 1)   # kleines V an der rechten Spitze
    t.backward(size)

    # zurück in die ursprüngliche Richtung
    t.left(angle / 2)

    # d) Warum muss die Turtle am Ende wieder in die ursprüngliche Richtung schauen?
    # Der aufrufende draw_v-Aufruf verlässt sich darauf, dass die Turtle nach dem
    # rekursiven Aufruf genau so dasteht wie vorher. Direkt danach macht er
    # backward(size) und right(angle). Schaut die Turtle in eine andere Richtung,
    # geht backward(size) nicht zurück zum Knick, sondern irgendwohin, und der
    # rechte Arm wird im falschen Winkel gezeichnet. Weil jede Ebene diesen Fehler
    # an die nächste weitergibt, verstärkt er sich mit jedem Level und das Fraktal
    # wird völlig verzerrt.


# c) Fraktal mit Level 4, V zeigt nach oben
screen = turtle.Screen()
t = turtle.Turtle()
t.speed(0)

t.penup()
t.goto(0, -200)      # Startpunkt weiter unten, damit alles Platz hat
t.setheading(90)     # nach oben schauen
t.pendown()

draw_v(t, 150, 60, 4)
# Andere Winkel zum Ausprobieren:
# draw_v(t, 150, 40, 4)
# draw_v(t, 150, 90, 4)

screen.mainloop() # Damit das Fenster offen bleibt, bis es geschlossen wird
