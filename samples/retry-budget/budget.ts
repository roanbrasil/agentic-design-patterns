declare const process: { argv: string[] };
const retries = Number(process.argv[3]);
let count = 0;
for (const outcome of process.argv[2]) {
  count++;
  if (outcome !== "T" || count > retries) break;
}
console.log(count);
