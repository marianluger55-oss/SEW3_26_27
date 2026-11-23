double sum (double a, double b)
{
    // a und b sind Parameter
    // Call by Value: a und b sind Kopien der Argumente, die an die Methode übergeben werden. 
    double sum = a + b;
    a = 1; // diese Zuweisung hat keine Auswirkungen auf die Werte von a und b, die an die Methode übergeben wurden. (außerhalb der Methode)
    return sum; 
}

void Switch(ref double a, ref double b) // ref: Parameter wird als Referenz übergeben, d.h. die Werte von a und b werden direkt geändert
{
    //Call by Reference: a und b sind Referenzen auf die Argumente, die an die Methode übergeben werden.
    double temp = a;
    a = b;
    b = temp;
}

void GenerateRandomNumber(out double number) //Schlüsselwort out: Parameter als Referenz, aber ohne vorherige Initialisierung. 
{
        Random random = new Random();
        number = random.NextDouble();
}

double a = 2.5, b = 3.5;

Console.WriteLine($"Summe von {a} und {b} ist: {sum(a, b)}"); // a und b sind Argumente 
    

Console.WriteLine($"a: {a}, b: {b}");


Switch(ref a, ref b);
Console.WriteLine($"a: {a}, b: {b}"); //Änderungen an a und b innerhalb der Methode sind hier wirksam. 

double randomNumber; 
GenerateRandomNumber(out randomNumber); // out: Parameter muss nicht initialisiert werden, da die Methode den Wert zuweist.
Console.WriteLine($"Zufallszahl: {randomNumber}");
// hier hat randomNumber einen Wert, da die Methode GenerateRandomNumber den Wert zugewiesen hat.