<?php
/**
 * PRM4U API Client for PHP
 * =========================
 *
 * Works with PHP 7.4+ and requires the cURL extension (enabled by default).
 *
 * Usage:
 *   require_once 'prm4u.php';
 *   $api = new PRM4U('YOUR_API_KEY');
 *
 *   $balance = $api->balance();
 *   echo "Balance: $" . $balance['balance'];
 */

class PRM4UError extends Exception {}

class PRM4U
{
    private string $apiKey;
    private string $apiUrl;

    /**
     * Create a new PRM4U API client.
     *
     * @param string $apiKey Your API key from prm4u.com dashboard
     * @param string $apiUrl API endpoint URL (optional)
     */
    public function __construct(string $apiKey, string $apiUrl = 'https://prm4u.com/api/v2')
    {
        $this->apiKey = $apiKey;
        $this->apiUrl = $apiUrl;
    }

    /**
     * Send a POST request to the API.
     *
     * @param array $params Request parameters
     * @return array|list Parsed JSON response
     * @throws PRM4UError If the API returns an error
     */
    private function request(array $params)
    {
        $params['key'] = $this->apiKey;

        $ch = curl_init($this->apiUrl);
        curl_setopt_array($ch, [
            CURLOPT_POST           => true,
            CURLOPT_POSTFIELDS     => http_build_query($params),
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT        => 30,
            CURLOPT_HTTPHEADER     => [
                'Content-Type: application/x-www-form-urlencoded',
                'User-Agent: PRM4U-PHP-Client/1.0',
            ],
        ]);

        $response = curl_exec($ch);

        if (curl_errno($ch)) {
            $error = curl_error($ch);
            curl_close($ch);
            throw new PRM4UError("cURL error: $error");
        }

        curl_close($ch);

        $result = json_decode($response, true);

        if (json_last_error() !== JSON_ERROR_NONE) {
            throw new PRM4UError('Invalid JSON response');
        }

        if (is_array($result) && isset($result['error'])) {
            throw new PRM4UError($result['error']);
        }

        return $result;
    }

    // ── Services ──────────────────────────────────────────────

    /**
     * Get all available services.
     *
     * @return array List of services
     */
    public function services(): array
    {
        return $this->request(['action' => 'services']);
    }

    // ── Orders ────────────────────────────────────────────────

    /**
     * Place a new order.
     *
     * @param array $options Order parameters (service, link, quantity, etc.)
     * @return array ['order' => 23501]
     *
     * Example:
     *   $order = $api->addOrder([
     *       'service'  => 1,
     *       'link'     => 'https://instagram.com/username',
     *       'quantity' => 1000,
     *   ]);
     */
    public function addOrder(array $options): array
    {
        $options['action'] = 'add';
        return $this->request($options);
    }

    /**
     * Check status of a single order.
     *
     * @param int $orderId Order ID
     * @return array Status info
     */
    public function orderStatus(int $orderId): array
    {
        return $this->request(['action' => 'status', 'order' => $orderId]);
    }

    /**
     * Check status of multiple orders (max 100).
     *
     * @param array $orderIds Array of order IDs
     * @return array Keyed by order ID
     */
    public function ordersStatus(array $orderIds): array
    {
        $ids = implode(',', array_slice($orderIds, 0, 100));
        return $this->request(['action' => 'status', 'orders' => $ids]);
    }

    // ── Refills ───────────────────────────────────────────────

    /**
     * Request a refill for a single order.
     *
     * @param int $orderId Order ID
     * @return array ['refill' => 1]
     */
    public function createRefill(int $orderId): array
    {
        return $this->request(['action' => 'refill', 'order' => $orderId]);
    }

    /**
     * Request refills for multiple orders (max 100).
     *
     * @param array $orderIds Array of order IDs
     * @return array
     */
    public function createRefills(array $orderIds): array
    {
        $ids = implode(',', array_slice($orderIds, 0, 100));
        return $this->request(['action' => 'refill', 'orders' => $ids]);
    }

    /**
     * Check refill status.
     *
     * @param int $refillId Refill ID
     * @return array ['status' => 'Completed']
     */
    public function refillStatus(int $refillId): array
    {
        return $this->request(['action' => 'refill_status', 'refill' => $refillId]);
    }

    /**
     * Check multiple refill statuses (max 100).
     *
     * @param array $refillIds Array of refill IDs
     * @return array
     */
    public function refillsStatus(array $refillIds): array
    {
        $ids = implode(',', array_slice($refillIds, 0, 100));
        return $this->request(['action' => 'refill_status', 'refills' => $ids]);
    }

    // ── Cancel ────────────────────────────────────────────────

    /**
     * Cancel one or more orders (max 100).
     *
     * @param array $orderIds Array of order IDs
     * @return array
     */
    public function cancelOrders(array $orderIds): array
    {
        $ids = implode(',', array_slice($orderIds, 0, 100));
        return $this->request(['action' => 'cancel', 'orders' => $ids]);
    }

    // ── Balance ───────────────────────────────────────────────

    /**
     * Check your account balance.
     *
     * @return array ['balance' => '100.84', 'currency' => 'USD']
     */
    public function balance(): array
    {
        return $this->request(['action' => 'balance']);
    }
}

// ── Quick example (run from command line) ────────────────────
// php prm4u.php YOUR_API_KEY

if (php_sapi_name() === 'cli' && isset($argv[1])) {
    $api = new PRM4U($argv[1]);

    echo str_repeat('=', 50) . "\n";

    // Check balance
    echo "Balance: ";
    try {
        $bal = $api->balance();
        echo '$' . $bal['balance'] . ' ' . $bal['currency'] . "\n";
    } catch (PRM4UError $e) {
        echo "Error: " . $e->getMessage() . "\n";
    }

    // List services
    echo "\nFirst 5 services:\n";
    echo str_repeat('-', 50) . "\n";
    try {
        $services = $api->services();
        foreach (array_slice($services, 0, 5) as $s) {
            printf("  [%4d] %s\n", $s['service'], substr($s['name'], 0, 50));
            printf("         \$%s/1K | Min: %s | Max: %s\n\n", $s['rate'], $s['min'], $s['max']);
        }
        echo "Total services: " . count($services) . "\n";
    } catch (PRM4UError $e) {
        echo "Error: " . $e->getMessage() . "\n";
    }

    echo str_repeat('=', 50) . "\n";
}
