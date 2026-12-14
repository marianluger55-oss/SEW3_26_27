import turtle

def draw(t, size, level):
    if level == 0:
        return

    for i in range(6):
        t.forward(size)
        draw(t, size / 3, level - 1)
        t.back(size)
        t.right(60)
        
bob = turtle.Turtle()
bob.speed(0)

draw(bob, 100, 3)

bob.hideturtle()
turtle.done()
