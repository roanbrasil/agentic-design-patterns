declare const process: { argv: string[] };
const [tenant, statusCode, distance, subscribers, sourceId] = process.argv.slice(2);
if (tenant !== "blue") {
  console.log("denied");
} else {
  const targets = statusCode === "closed" ? subscribers : "audit";
  const invalidate = statusCode === "open" && Number(distance) <= 3;
  console.log(targets + (invalidate ? ":invalidate:" : ":keep:") + sourceId);
}
