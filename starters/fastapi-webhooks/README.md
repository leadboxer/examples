# FastAPI: receive LeadBoxer webhooks

Gets a message when a lead visits your site, enters a segment or gets a tag. Checks the signature, skips doubles, answers at once and does the work in the background.

```bash
pip install -r requirements.txt
export LEADBOXER_WEBHOOK_SECRET="whsec_..."
uvicorn main:app --port 8000
```

1. Make the app reachable over HTTPS, on your server or with a tunnel.
2. Create the webhook. The answer holds the `id` and the `secret`, which is shown only once:

   ```bash
   curl -X POST https://api.leadboxer.com/v1/webhooks \
     -H "x-api-key: $LEADBOXER_API_KEY" -H "Content-Type: application/json" \
     -d '{"url": "https://YOUR_DOMAIN/leadboxer/webhook", "eventTypes": ["lead"], "datasetId": "YOUR_DATASET_ID"}'
   ```

3. Restart the app with that secret, and send a test message:

   ```bash
   curl -X POST https://api.leadboxer.com/v1/webhooks/WEBHOOK_ID/test -H "x-api-key: $LEADBOXER_API_KEY"
   ```

Put your own work in `handle()` in [`main.py`](main.py). Each delivered lead costs 1 credit. Add a segment to get only the leads you want: see the [webhooks guide](https://developers.leadboxer.com/docs/webhooks-guide).

No key yet? [Get a free one](https://signup.leadboxer.com/?from=examples-fastapi).
