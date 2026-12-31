<?php
// Who has this job title at a company? 10 credits, free when no one is found.
// Usage: php persona-lookup.php example.com "Head of Marketing"

[, $domain, $jobTitle] = $argv;

$curl = curl_init("https://api.leadboxer.com/v1/persona-lookup");
curl_setopt_array($curl, [
    CURLOPT_POSTFIELDS => json_encode(["domain" => $domain, "jobTitles" => [$jobTitle], "limit" => 5]),
    CURLOPT_HTTPHEADER => ["x-api-key: " . getenv("LEADBOXER_API_KEY"), "Content-Type: application/json"],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
]);
$body = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);

if ($status === 404) {
    fwrite(STDERR, "No one found. Nothing was charged.\n");
    exit(1);
}
if ($status !== 200) {
    fwrite(STDERR, "LeadBoxer answered $status: $body\n");
    exit(1);
}
$result = json_decode($body, true);

foreach ($result["people"] as $person) {
    echo "{$person["fullName"]} | {$person["title"]} | {$person["linkedinUrl"]}\n";
}
