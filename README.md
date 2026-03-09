### AI Call Center

AI outbound calling with ElevenLabs

### Installation

1. **Create the app** (if not already created):
   ```bash
   cd ~/frappe-bench
   bench new-app ai_call_center
   ```

2. **Install on a site**:
   ```bash
   bench --site site1.local install-app ai_call_center
   ```

3. **Run migrations** (with bench services running):
   ```bash
   bench start   # in one terminal
   bench --site site1.local migrate   # in another
   ```

4. **Configure ElevenLabs**:
   - Go to **AI Call Center Settings** (search in Desk).
   - Set **ElevenLabs API Key** (from ElevenLabs dashboard).
   - Or set in `site_config.json`: `"elevenlabs_api_key": "your-key"`.

5. **Webhook in ElevenLabs**:
   - Set callback URL to: `https://your-site.com/api/method/ai_call_center.api.elevenlabs_callback`

### Usage

- Create **AI Call Queue** records with Customer Name, Phone Number, and optional Lead Reference.
- Status defaults to **Pending**. The scheduler (every 1 minute) sends pending/failed (retry) records to ElevenLabs.
- After the call, ElevenLabs POSTs to the webhook; the app updates status, transcript, and response, then triggers the next call.
- **Report**: Open **AI Call Center Summary** for Total Calls, Approved, Rejected, No Answer, Pending, Conversion Rate.
- **Permissions**: Only System Manager and Sales Manager can access the module.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/ai_call_center
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
