# Market Report Briefing Pack — Revenue Subproduct Proposal

Status: isolated MVP implementation added on this branch; free sample only; not priced, not for sale.
Date: 2026-12-27
Repository: Namjooehsan/Poroje04
Branch: revenue/market-report-briefing-pack

## 1. Product hypothesis

Offer a user-requested, one-time "Market Briefing Pack" inside the Telegram bot: a clearly timestamped, source-linked snapshot for a small user-selected watchlist, with a concise explanation of observable market facts and explicit data limitations.

This is a hypothesis, not validated Persian-market demand. Do not market it as a signal service, investment advice, whale tracker, guaranteed forecast, or live professional terminal.

## 2. Why this is a plausible test

Public competitor pages show that users can access crypto alerts and market analytics through both free and paid tiers:

- CryptoMeter lists a free tier with up to five alerts and a Premium tier at USD 14.99/month: https://www.cryptometer.io/pricing
- CoinGecko Premium lists wallet tracking and advanced analytics, starting at USD 8.32/month after its trial (taxes excluded): https://www.coingecko.com/en/premium/pricing
- diverBot lists free BTC/ETH access and a paid 30-day subscription at USD 29.99: https://diverbot.app/

These pages establish competitor monetization patterns, not willingness to pay for this project, not Persian-language demand, and not a recommended price. Validate demand with voluntary feedback and a free sample before setting any price.

## 3. Target customer and job to be done

Target: Persian-speaking users who already read public spot-market data and want a compact, reproducible briefing for a small watchlist.

Job: "Help me understand what the public data says about my selected symbols at a specific time, without presenting the output as a guaranteed trade signal."

Exclude users seeking personalized financial advice, guaranteed returns, trade execution, or private exchange-account access.

## 4. MVP scope

### Included in the proposed MVP
- User chooses from a bounded list of supported USDT spot symbols.
- Generate a one-time briefing using public Binance Spot endpoints already used by the project.
- Each briefing records UTC timestamp, source endpoint/provider, symbol, 24-hour change, quote volume, hourly candles and the 20-hour SMA calculation.
- Clearly label missing, stale, partial, or unavailable data; never infer buy/sell volume from aggregate ticker data.
- Include a short factual summary and a separate interpretation section.
- Store the generated report and its source snapshot persistently before offering any paid delivery.
- Provide a free sample and collect voluntary feedback before any price is configured.
- Admin review remains required for any public-channel publication.

### Explicitly out of scope
- Trade execution, exchange API keys, portfolio custody, wallet signing, or withdrawals.
- On-chain wallet identity or whale attribution.
- Buy/sell recommendations, profit promises, guaranteed forecasts, or personalized advice.
- Automatic publication or unreviewed delivery.
- Third-party paid data providers in the zero-cost MVP.
- Public checkout until payment and support paths pass end-to-end tests.

## 5. Proposed customer journey

1. User opens the bot and reads the product description and data limitations.
2. User selects supported symbols and requests a sample briefing.
3. The bot shows the sample with a timestamp and source links.
4. User submits optional feedback; no unsolicited messages are sent.
5. Only after the free sample, data quality, persistence, support and refund handling are verified may the owner choose to configure a one-time XTR price.
6. For a paid order, create a unique order ID and invoice payload; validate user, product, amount and currency at pre-checkout.
7. Deliver only after receiving and validating Telegram's successful_payment update; persist the Telegram charge ID and an idempotent fulfillment record.
8. Provide /paysupport and a documented refund process.

## 6. Payment and compliance boundary

This is a digital product sold inside a Telegram bot. Telegram's official Bot Payments documentation requires Telegram Stars with currency XTR for digital goods and services inside Telegram. Do not route this purchase through crypto, a bank gateway, or the separate NOVA Wallet.

Official references:
- https://core.telegram.org/bots/payments-stars
- https://core.telegram.org/bots/api#successfulpayment
- https://telegram.org/tos/bot-developers

No price is proposed in code or environment variables. A zero price/disabled state remains the default until the owner explicitly approves a commercial pilot. A payment invoice or pre-checkout approval is not proof of payment; fulfillment requires successful_payment and persistent reconciliation.

## 7. Data model proposal

- briefing: id, owner_user_id, created_at_utc, status, language, source_version
- briefing_symbol: briefing_id, symbol, as_of_utc, source, payload_json, quality_status
- briefing_section: briefing_id, section_type, content, source_refs
- order: id, owner_user_id, product_code, amount_xtr, currency, invoice_payload_hash, state, created_at_utc
- payment: order_id, telegram_payment_charge_id, total_amount, currency, paid_at_utc, refund_state
- fulfillment: order_id, briefing_id, delivered_at_utc, idempotency_key

Use unique constraints for order IDs, invoice payload hashes, Telegram charge IDs and fulfillment per order. Keep an append-only audit trail for state transitions. Never store bot tokens, private keys, seed phrases, OTPs or payment credentials in the database or repository.

## 8. Technical prerequisites and blockers

The current README and app.py indicate:
- Market data is fetched from public Binance Spot endpoints.
- The report currently covers BTC, ETH, BNB, SOL and XRP.
- Drafts are stored in an in-memory DRAFTS dictionary and disappear on restart.
- The existing tests cover health, invalid webhook secret and symbol validation only.
- No payment or subscription flow is present in this repository's current app.py.

Therefore this product is NOT ready for sale. The first isolated implementation slice now includes:
- A user-initiated `/sample [symbols]` command for up to three supported symbols; no unsolicited messages are sent.
- SQLite persistence of the sample text, selected symbols, user/chat identifiers, UTC timestamp and source payload.
- Tests for the sample command, symbol validation and persistence across database connections.

Remaining milestones:
1. Verify the hosted deployment has a durable volume and configure `BRIEFINGS_DB_PATH`.
2. Add tests for stale/partial data, authorization boundaries and full restart recovery in the deployment environment.
3. Add a test-mode Telegram Stars flow with unique payloads, amount/user checks and idempotent fulfillment.
4. Add /paysupport, refund bookkeeping and reconciliation.
5. Run sandbox/test-environment end-to-end tests.
6. Owner review of content, support terms, and proposed price.
7. Only then consider a limited commercial pilot.

## 9. Acceptance criteria

- A briefing can be generated for supported symbols and records an explicit as-of timestamp and source.
- Missing or stale data is visible; the system never fabricates values.
- Briefings survive application restart.
- Unauthorized users cannot approve or publish reports.
- Repeated webhook delivery cannot create duplicate orders or duplicate fulfillment.
- No service is delivered for invoice creation or pre-checkout approval alone.
- Only a matching successful_payment event can mark an order paid.
- Digital goods use XTR inside Telegram.
- /paysupport is available and refund state is auditable.
- No live payment is enabled until all tests and owner approval are complete.

## 10. Validation plan and KPIs

Run a no-charge validation first:
- Number of voluntary sample requests.
- Sample completion rate.
- Share of users who voluntarily request a second briefing.
- Data-quality failure rate and report correction rate.
- Time and infrastructure cost per briefing.
- Qualitative feedback on clarity and usefulness.

Do not infer willingness to pay from clicks or competitor prices. A paid pilot requires a separately approved price and payment activation.

## 11. Decision gate

Proceed to implementation only after confirming:
- persistent storage is available within the existing free quota;
- public data terms permit the intended display and redistribution;
- support and refund handling can be staffed;
- tests pass in an isolated environment;
- the owner approves the exact product description and price.

Current state: free sample workflow is committed to this isolated branch. No checkout, no price, no live payment, no public commercial offer, no production changes.
