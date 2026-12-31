<?php
// Who is behind a work email? 50 credits, free when no one is found.
// Usage: php email-lookup.php jane@example.com

$email = $argv[1];

$curl = curl_init("https://api.leadboxer.com/v1/email-lookup");
curl_setopt_array($curl, [
    CURLOPT_POSTFIELDS => json_encode(["email" => $email]),
    CURLOPT_HTTPHEADER => ["x-api-key: " . getenv("LEADBOXER_API_KEY"), "Content-Type: application/json"],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
]);
$body = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);

if ($status === 404) {
    fwrite(STDERR, "No profile found. Nothing was charged.\n");
    exit(1);
}
if ($status !== 200) {
    fwrite(STDERR, "LeadBoxer answered $status: $body\n");
    exit(1);
}
$result = json_decode($body, true);

echo $result["fullName"] ?? "", "\n";
echo $result["headline"] ?? "", "\n";
echo $result["location"] ?? "", "\n";
