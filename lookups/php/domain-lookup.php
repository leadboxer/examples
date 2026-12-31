<?php
// Company details for a domain. 10 credits, free when the domain is not found.
// Usage: php domain-lookup.php leadboxer.com

$domain = $argv[1] ?? "leadboxer.com";

$curl = curl_init("https://api.leadboxer.com/v1/domain-lookup?" . http_build_query(["domain" => $domain]));
curl_setopt_array($curl, [
    CURLOPT_HTTPHEADER => ["x-api-key: " . getenv("LEADBOXER_API_KEY")],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
]);
$body = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);

if ($status === 404) {
    fwrite(STDERR, "Domain not found. Nothing was charged.\n");
    exit(1);
}
if ($status !== 200) {
    fwrite(STDERR, "LeadBoxer answered $status: $body\n");
    exit(1);
}
$result = json_decode($body, true);

echo $result["organizationName"] ?? "", "\n";
echo $result["organizationIndustryName"] ?? "", "\n";
echo $result["organizationEmployeeCountRangeName"] ?? "", "\n";
