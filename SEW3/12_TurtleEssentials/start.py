import turtle # wie using

kylian = turtle.Turtle() # es wird ein Objekt von der Klasse Turtle instanziert (erzeugt) 
                         # namespace + Klassenname -> Konstruktoraufruf
kylian.forward(100)
kylian.right(90)
kylian.forward(50)
kylian.back(150)
kylian.penup()
kylian.back(50) 
kylian.pendown()
kylian.right(90)
kylian.forward(100) 

kylian.goto(0, 0)
kylian.goto(100, 100)

kylian.hideturtle()
turtle.done()

