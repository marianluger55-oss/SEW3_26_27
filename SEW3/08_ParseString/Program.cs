




Console.WriteLine("Bitte irgendetwas eingeben");
string input = Console.ReadLine() ?? string.Empty; // Null Coalescing Operator: Wenn Console.ReadLine() null zurückgibt, wird string.Empty verwendet.

//Hat der Benutzer eine ganze Zahl eingegeben?

int number;
if(int.TryParse(input, out number)) // TryParse gibt true zurück, wenn die Eingabe erfolgreich in eine ganze Zahl konvertiert werden konnte. Ansonsten false.
{
    Console.WriteLine($"Die eingegebene Zahl ist: {number}");
}

double doubleNumber;
if (double.TryParse(input, out doubleNumber)) // TryParse gibt true zurück, wenn die Eingabe erfolgreich in eine double Zahl konvertiert werden konnte. Ansonsten false.
{
    Console.WriteLine($"Die eingegebene Zahl ist: {doubleNumber}");
}
