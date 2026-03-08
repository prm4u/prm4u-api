/**
 * PRM4U API — Step-by-step Examples (Node.js)
 * =============================================
 *
 * Run: node example.js YOUR_API_KEY
 *
 * Requires Node.js 18+ (for built-in fetch).
 */

const PRM4U = require('./prm4u');

async function main() {
  const apiKey = process.argv[2];
  if (!apiKey) {
    console.log('Usage: node example.js YOUR_API_KEY');
    process.exit(1);
  }

  const api = new PRM4U(apiKey);

  // ── 1. Check balance ──────────────────────────────────────
  console.log('='.repeat(50));
  console.log('1. Checking balance...');
  try {
    const balance = await api.balance();
    console.log(`   Balance: $${balance.balance} ${balance.currency}`);
  } catch (e) {
    console.log(`   Error: ${e.message}`);
  }

  // ── 2. List services ──────────────────────────────────────
  console.log('\n2. Fetching services...');
  try {
    const services = await api.services();
    console.log(`   Total services: ${services.length}`);
    console.log('\n   First 5 services:');
    services.slice(0, 5).forEach(s => {
      console.log(`   [${String(s.service).padStart(4)}] ${s.name.slice(0, 50)}`);
      console.log(`          $${s.rate}/1K | Min: ${s.min} | Max: ${s.max}`);
    });
  } catch (e) {
    console.log(`   Error: ${e.message}`);
  }

  // ── 3. Place an order (example — uncomment to run) ────────
  // console.log('\n3. Placing order...');
  // try {
  //   const order = await api.addOrder({
  //     service: 1,
  //     link: 'https://instagram.com/username',
  //     quantity: 1000,
  //   });
  //   console.log(`   Order #${order.order} placed!`);
  //
  //   // Check status
  //   const status = await api.orderStatus(order.order);
  //   console.log(`   Status: ${status.status}`);
  // } catch (e) {
  //   console.log(`   Error: ${e.message}`);
  // }

  // ── 4. Price calculator ───────────────────────────────────
  console.log('\n3. Price calculator:');
  function calcPrice(rate, quantity) {
    return ((parseFloat(rate) / 1000) * quantity).toFixed(2);
  }
  console.log(`   1000 units at $0.90/1K = $${calcPrice('0.90', 1000)}`);
  console.log(`   5000 units at $1.50/1K = $${calcPrice('1.50', 5000)}`);
  console.log(`   10000 units at $0.45/1K = $${calcPrice('0.45', 10000)}`);

  console.log('\n' + '='.repeat(50));
}

main().catch(e => console.error('Fatal:', e.message));
