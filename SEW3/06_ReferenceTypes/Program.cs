

unsafe
{
    int x = 42;
    int* p = &x; // p ist ein Zeiger auf x
    Console.WriteLine($"Sepicheradresse von x: {(nuint)p}");
}

int i = 42;     //Value Type
int? j = 43;    //Nullable Value Type --> Boxing: Value Type wird in einen Reference Type umgewandelt


j = null;

Random rand = new Random();
int randomNumber = rand.Next(1, 100); // Value Type)
if (randomNumber < 50)
{
    j = randomNumber;

}
else
{
    j = null;
}

// j hat möglicherweise einen Wert, aber nicht sicher 
if (j.HasValue)
{
    Console.WriteLine($"j hat einen Wert: {j.Value}");

}

Console.WriteLine($"j: {j.GetValueOrDefault()}"); // Giebt den Wert von j zurück, oder 0, wenn j null ist.
Console.WriteLine($"j: {j.GetValueOrDefault(-5)}"); // Giebt den Wert von j zurück, oder -5, wenn j null ist.
Console.WriteLine($"j: {j ?? 0}"); // Weil Zeile 31
Console.WriteLine($"j: {j ?? -5}"); // Weil Zeile 32

int? k = 67;

// an diser Stelle weiß ich, dass k einen Wert hat, da ich eds gerade initilisiert habe.
// ich darf den Null Forgiving operator verwenden, da ich weiß, dass k nicht null ist.

Console.WriteLine($"k: {k!.Value}"); // Null Forgiving Operator --> wenn ih es 100% scher weiß