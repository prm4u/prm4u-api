// PRM4U API Client for Go
// ========================
//
// Usage:
//   go run main.go YOUR_API_KEY
//
// Or import the client in your project:
//   api := NewPRM4U("YOUR_API_KEY")
//   balance, err := api.Balance()

package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

// PRM4UError represents an API error
type PRM4UError struct {
	Message string
}

func (e *PRM4UError) Error() string {
	return e.Message
}

// PRM4U is the API client
type PRM4U struct {
	APIKey string
	APIURL string
	Client *http.Client
}

// NewPRM4U creates a new API client
func NewPRM4U(apiKey string) *PRM4U {
	return &PRM4U{
		APIKey: apiKey,
		APIURL: "https://prm4u.com/api/v2",
		Client: &http.Client{Timeout: 30 * time.Second},
	}
}

// request sends a POST request to the API
func (p *PRM4U) request(params url.Values) (json.RawMessage, error) {
	params.Set("key", p.APIKey)

	resp, err := p.Client.Post(p.APIURL, "application/x-www-form-urlencoded", strings.NewReader(params.Encode()))
	if err != nil {
		return nil, fmt.Errorf("request failed: %w", err)
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, fmt.Errorf("read body failed: %w", err)
	}

	// Check for error response
	var errResp struct {
		Error string `json:"error"`
	}
	if json.Unmarshal(body, &errResp) == nil && errResp.Error != "" {
		return nil, &PRM4UError{Message: errResp.Error}
	}

	return json.RawMessage(body), nil
}

// ── Types ───────────────────────────────────────────────────

// Service represents an available service
type Service struct {
	ID       int    `json:"service"`
	Name     string `json:"name"`
	Type     string `json:"type"`
	Category string `json:"category"`
	Rate     string `json:"rate"`
	Min      string `json:"min"`
	Max      string `json:"max"`
	Refill   bool   `json:"refill"`
	Cancel   bool   `json:"cancel"`
}

// OrderResult is returned when placing an order
type OrderResult struct {
	Order int `json:"order"`
}

// OrderStatus contains order status info
type OrderStatus struct {
	Charge     string `json:"charge"`
	StartCount string `json:"start_count"`
	Status     string `json:"status"`
	Remains    string `json:"remains"`
	Currency   string `json:"currency"`
}

// BalanceInfo contains balance information
type BalanceInfo struct {
	Balance  string `json:"balance"`
	Currency string `json:"currency"`
}

// ── Methods ─────────────────────────────────────────────────

// Services returns all available services
func (p *PRM4U) Services() ([]Service, error) {
	raw, err := p.request(url.Values{"action": {"services"}})
	if err != nil {
		return nil, err
	}
	var services []Service
	return services, json.Unmarshal(raw, &services)
}

// AddOrder places a new order
func (p *PRM4U) AddOrder(params map[string]string) (*OrderResult, error) {
	v := url.Values{"action": {"add"}}
	for k, val := range params {
		v.Set(k, val)
	}
	raw, err := p.request(v)
	if err != nil {
		return nil, err
	}
	var result OrderResult
	return &result, json.Unmarshal(raw, &result)
}

// OrderStatusByID checks a single order status
func (p *PRM4U) OrderStatusByID(orderID int) (*OrderStatus, error) {
	raw, err := p.request(url.Values{
		"action": {"status"},
		"order":  {fmt.Sprintf("%d", orderID)},
	})
	if err != nil {
		return nil, err
	}
	var status OrderStatus
	return &status, json.Unmarshal(raw, &status)
}

// Balance checks account balance
func (p *PRM4U) Balance() (*BalanceInfo, error) {
	raw, err := p.request(url.Values{"action": {"balance"}})
	if err != nil {
		return nil, err
	}
	var info BalanceInfo
	return &info, json.Unmarshal(raw, &info)
}

// ── Main (example) ──────────────────────────────────────────

func main() {
	if len(os.Args) < 2 {
		fmt.Println("Usage: go run main.go YOUR_API_KEY")
		os.Exit(1)
	}

	api := NewPRM4U(os.Args[1])

	// 1. Check balance
	fmt.Println(strings.Repeat("=", 50))
	fmt.Println("Checking balance...")
	balance, err := api.Balance()
	if err != nil {
		fmt.Printf("  Error: %s\n", err)
	} else {
		fmt.Printf("  Balance: $%s %s\n", balance.Balance, balance.Currency)
	}

	// 2. List services
	fmt.Println("\nFirst 5 services:")
	fmt.Println(strings.Repeat("-", 50))
	services, err := api.Services()
	if err != nil {
		fmt.Printf("  Error: %s\n", err)
	} else {
		limit := 5
		if len(services) < limit {
			limit = len(services)
		}
		for _, s := range services[:limit] {
			name := s.Name
			if len(name) > 50 {
				name = name[:50]
			}
			fmt.Printf("  [%4d] %s\n", s.ID, name)
			fmt.Printf("         $%s/1K | Min: %s | Max: %s\n\n", s.Rate, s.Min, s.Max)
		}
		fmt.Printf("Total services: %d\n", len(services))
	}

	fmt.Println(strings.Repeat("=", 50))
}
