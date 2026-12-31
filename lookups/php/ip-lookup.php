<?php
// Which company is behind an IP address? 20 credits, free when no company is found.
// Usage: php ip-lookup.php 193.8.9.0

$ip = $argv[1] ?? "193.8.9.0";

$curl = curl_init("https://api.leadboxer.com/v1/ip-lookup?" . http_build_query(["ip" => $ip]));
curl_setopt_array($curl, [
    CURLOPT_HTTPHEADER => ["x-api-key: " . getenv("LEADBOXER_API_KEY")],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
]);
$body = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);

if ($status === 404) {
    fwrite(STDERR, "No company found, or only an internet provider. Nothing was charged.\n");
    exit(1);
}
if ($status !== 200) {
    fwrite(STDERR, "LeadBoxer answered $status: $body\n");
    exit(1);
}
$result = json_decode($body, true);

if (empty($result["ipDomain"])) {
    fwrite(STDERR, "No company found, or only an internet provider. Nothing was charged.\n");
    exit(1);
}
echo $result["ipOrganization"] ?? "", "\n";
echo $result["ipDomain"] ?? "", "\n";
echo $result["ipUsageType"] ?? "", "\n";
