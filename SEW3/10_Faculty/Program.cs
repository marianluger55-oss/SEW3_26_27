Console.WriteLine("Hello, World!");

int Faculty(int number)
{
    // Basisfall
    if (number == 1)
    {
        return 1;
    }
    
    // rekursiver Fall
    int f = number * Faculty(number - 1);
    return f;
}

Console.Write("Bitte eine Zahl eingeben: ");

string input = Console.ReadLine() ?? "";

int number; 

if(int.TryParse(input, out number))
{
    int result = Faculty(number); 
    Console.WriteLine($"Fakultät von {number} ist: {result}");
}