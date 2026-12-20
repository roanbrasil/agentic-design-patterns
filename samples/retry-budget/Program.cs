int retries = int.Parse(args[1]);
int count = 0;
foreach (char outcome in args[0])
{
    count++;
    if (outcome != 'T' || count > retries) break;
}
System.Console.WriteLine(count);
