class Budget {
    public static void main(String[] args) {
        int retries = Integer.parseInt(args[1]);
        int count = 0;
        for (char event : args[0].toCharArray()) {
            count++;
            if (event != 'T' || count > retries) break;
        }
        System.out.println(count);
    }
}
