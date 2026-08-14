# AWS Marketplace integration (SaaS API-based AI Agent listing)

Status: backend deployed on tokio1 host, waiting on AWS seller credentials.

## Deployment layout (tokio1 host, NOT the wordpress container)

- Code: `/opt/zettai/api/zettai_agent_api.py` (deployed copy of `api/zettai_agent_api.py` in this repo)
- Service: `systemctl status zettai-agent-api` (systemd, auto-restart, listens on 127.0.0.1:8787)
- Env/secrets: `/opt/zettai/zettai-api.env` (root-only; dev-login secret, SNS path secret, AWS creds go here)
- DB: `/opt/zettai/data/zettai_agent_api.sqlite3` (sqlite, WAL)
- Routing: `/etc/nginx/conf.d/zettai.us.conf` proxies `/health`, `/api/`, `/auth/`, `/v1/`, `/aws/` to the API; everything else still goes to the static site in the wordpress container. Public entry stays cloudflared → host nginx :80.

The API runs on the host (not in container 609) because the container only has
Python 3.6 and no volume mounts — anything stored in it dies if the container
is recreated.

## Endpoints added for the Marketplace

- `POST /aws/fulfill` — the listing's **fulfillment URL** (`https://zettai.us/aws/fulfill`).
  AWS POSTs `x-amzn-marketplace-token`; we call ResolveCustomer, then either
  link the logged-in user immediately or set a 1h registration cookie and
  redirect to `/agent-api/?aws=pending` for sign-in.
- `POST /api/aws/link` — logged-in user completes the link (consumes the cookie),
  then entitlements are synced via GetEntitlements.
- `GET /api/aws/status` — the user's marketplace subscriptions + entitlements.
- `POST /aws/sns/<ZETTAI_AWS_SNS_SECRET>` — SNS webhook for
  `aws-mp-subscription-notification` / `aws-mp-entitlement-notification`.
  Handles SubscriptionConfirmation automatically. On `unsubscribe-success` all
  of the customer's API keys are revoked (Marketplace compliance requirement).
  On `entitlement-updated` we re-pull GetEntitlements; zero active entitlement
  also revokes keys.
- `POST /api/tokens/revoke` `{id}` / `POST /api/tokens/rotate` `{id}` — key
  management (compliance requires customer-initiated rotate/invalidate).

AWS API calls (ResolveCustomer on the metering endpoint, GetEntitlements on
the entitlement endpoint) are signed with a stdlib SigV4 implementation —
no boto3 needed. Long-lived IAM user keys only (no session tokens).

## What to fill in `/opt/zettai/zettai-api.env` when ready

```
AWS_ACCESS_KEY_ID=...            # IAM user in the SELLER account (934646502074)
AWS_SECRET_ACCESS_KEY=...
AWS_MP_PRODUCT_CODE=...          # from the Partner Central draft
ZETTAI_AWS_SNS_TOPIC_ARNS=arn:aws:sns:us-east-1:...   # comma-separated allowlist
ZETTAI_AWS_ENTITLEMENT_TOKENS=0  # run-tokens granted per contract unit (0 = off)
```

Then `systemctl restart zettai-agent-api`.

IAM policy needed: `aws-marketplace:ResolveCustomer`,
`aws-marketplace:GetEntitlements`, `sns:Subscribe` (region us-east-1).

To subscribe the SNS topics to our webhook (run from the seller account):

```
aws sns subscribe --region us-east-1 \
  --topic-arn <aws-mp-subscription-notification arn> \
  --protocol https \
  --notification-endpoint "https://zettai.us/aws/sns/$(sudo grep ZETTAI_AWS_SNS_SECRET= /opt/zettai/zettai-api.env | cut -d= -f2)"
```

(repeat for the entitlement topic). Confirmation is automatic.

## Values to enter in the Partner Central listing wizard

- Fulfillment method: **Redirect to your website**
- Fulfillment URL: `https://zettai.us/aws/fulfill`
- Product type: AI Agent; endpoint URL: `https://zettai.us/v1/agent/run` (static)
- Authorization method: **API Keys** (Bearer; issued in the portal, rotate/revoke supported)

## Before submitting for AWS review

- [ ] Configure GitHub/Google OAuth apps (client id/secret into the env file)
  and set `ZETTAI_DEV_LOGIN=0`. Dev login is currently enabled but gated by
  `ZETTAI_DEV_LOGIN_SECRET`.
- [ ] Install/point `ZETTAI_SANDLOCK_BIN` at a working sandlock so
  `/v1/agent/run` actually executes (it currently returns 503
  executor_unavailable).
- [ ] Fill AWS creds + product code + topic ARNs (above), restart service.
- [ ] Complete Partner Central tax survey + bank account (blocks private offers).
