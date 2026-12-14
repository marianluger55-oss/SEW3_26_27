i = 5
x = i * 5 
y = 0.5 

print(x) 

if  x < 10: 
    # alles was in der Klammer stehen würde wir hier einmal eingerückt 
    print("Zahl ist kleiner als 10")
    print("...") 
else: 
    print("Zahl ist größer 10")

print("askdjö") 

print("While-Schleife")
i = 0
while i < 10: 
    i += 1 
    print(i)

print("For-Schleife")

for i in range(10): 
    print(i)

for i in range(1,11): #start, ende: 1,2,3,...,10,11
    print(i)

for i in range (1, 10, 3): #start, ende, inkrement
    print (i) 

for i in range(10, 1, -2): 
    print (i) 

#foreach 

number = [5, 8, 12, 7, 3, 9, 100, 200]
print(number[5])

for n in number: 
    print(n)
    print(f"Zahl: {n}") # statt $ -> f 

def add(x, y): 
    return x + y; 

print(add(4, 5)) 

# Console.ReadLine() 
text = input("Bitte einen Text eingeben: ") # returnvalue von input -> string 

inputAsText = input("Bitte wählen Sie eine Zahl")
a = int(inputAsText)    # Funktionsaufruf 
b = float(inputAsText) 
c = 5 * a 

