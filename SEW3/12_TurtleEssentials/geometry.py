# Zeichne ein 6eck
import turtle # wie using

kylian = turtle.Turtle()
kylian.speed(0)

for i in range (180): 
    kylian.forward(1000)
    kylian.back(1000)
    kylian.right(2)

kylian.hideturtle()
turtle.done()
