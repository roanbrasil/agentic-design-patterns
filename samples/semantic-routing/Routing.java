public class Routing {
    public static void main(String[] args) {
        if (!args[0].equals("blue")) {
            System.out.println("denied");
            return;
        }
        String targets = args[1].equals("closed") ? args[3] : "audit";
        boolean invalidate = args[1].equals("open") && Integer.parseInt(args[2]) <= 3;
        System.out.println(targets + (invalidate ? ":invalidate:" : ":keep:") + args[4]);
    }
}
