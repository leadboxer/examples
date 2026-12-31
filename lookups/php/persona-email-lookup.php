<?php
// The work email of one person. 25 credits, free when no email is found.
// Usage: php persona-email-lookup.php https://www.linkedin.com/in/janedoe

$linkedinUrl = $argv[1];

$curl = curl_init("https://api.leadboxer.com/v1/persona-email-lookup");
curl_setopt_array($curl, [
    CURLOPT_POSTFIELDS => json_encode(["linkedinUrl" => $linkedinUrl]),
    CURLOPT_HTTPHEADER => ["x-api-key: " . getenv("LEADBOXER_API_KEY"), "Content-Type: application/json"],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
]);
$body = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);

if ($status === 404) {
    fwrite(STDERR, "No email found. Nothing was charged.\n");
    exit(1);
}
if ($status !== 200) {
    fwrite(STDERR, "LeadBoxer answered $status: $body\n");
    exit(1);
}
$result = json_decode($body, true);

echo $result["email"] ?? "", "\n";
