using System;

if (args[0] != "blue") {
    Console.WriteLine("denied");
    return;
}
var targets = args[1] == "closed" ? args[3] : "audit";
var invalidate = args[1] == "open" && int.Parse(args[2]) <= 3;
Console.WriteLine(targets + (invalidate ? ":invalidate:" : ":keep:") + args[4]);
