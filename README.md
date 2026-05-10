# G2Ray

> Only works in places where you can open GitHub Codespaces

## ⚠️ Important Notice

**Please read this before using this project:**

This project creates and runs a V2Ray proxy server. While the intention is for legitimate use, **we strongly recommend using a separate GitHub account (not your main account) when forking and running this project**, as GitHub may restrict accounts that violate its terms of service.

## Overview

G2Ray is an automated setup for running a VLESS proxy through GitHub Codespaces. It provides a quick way to set up your own proxy server for accessing content from restricted regions.

## Setup

1. **Create or use a secondary GitHub account** (highly recommended)
2. Fork the repository to your account
3. Click the green **"Code"** button above
4. Go to the **"Codespaces"** tab
5. Click **"Create codespace on main"**
6. Wait for the setup to complete (usually 2-5 minutes)

## How to Use

1. **Wait for Codespace initialization** - The setup process takes a few minutes. All dependencies and configurations will be installed automatically.

2. **Get your VLESS link** - Once ready, your VLESS proxy link will be printed directly in the terminal

   ![Terminal Screenshot](./docs/screenshot.png)

3. **Import the link** - Copy the generated VLESS link and import it into:
   - V2RayNG (Android)
   - Clash Meta
   - Or any other proxy application that supports VLESS

## Important Notes

### GitHub Codespaces Quota
- GitHub provides **120 free compute hours per month** (per core)
- For a 2-core Codespace: 120 ÷ 2 = 60 hours/month
- **Stop your Codespace when not in use** to preserve your hours
- You can always restart it later when needed

### Compatible Networks
Tested on Shecan (free plan). If these IPs work for you, the proxy should be functional:
- `63.141.252.203`
- `50.7.5.83`
- `94.130.50.12`

If these IPs don't work, try different datacenters or ISPs from your region.

### Troubleshooting
- If the Codespace fails to start, try creating a new one
- Check that your GitHub account has Codespaces enabled
- Ensure you have enough compute hours remaining for the month
- For network issues, try switching proxy protocols in your client app

## Support the Project

If you find this project useful, consider supporting its development:

### Cryptocurrency Donations
- **Bitcoin**: `bc1qdwdpeqv0l8ala8tm46rtfeghuxl70een84npj3`
- **Ethereum**: `0x695CCF873d51E4C2dC1321b405C63BFE99c5a536`
- **Solana**: `C2d9u9nY2hZfxsi5Fwz1o5VjGGQujWmxeqZ3upKvHBfD`
- **TON Coin**: `UQAjStDMoMUusqRAuQGZ0Qbc2Th45yUUMdKlbhQ_6aS2TWlD`
- [Buy me a coffee ☕](https://www.buymeacoffee.com/amiremohamadi) (donate to the main REPO, he made it happen)

## Disclaimer

This tool is provided for educational and legitimate use only. Users are responsible for complying with their local laws and regulations regarding proxy usage. The author is not responsible for any misuse or legal consequences arising from the use of this tool.

## License

This project is open-source. Please check the LICENSE file for details.

---

## 🔆 Keep-Alive (Wake on Demand)

GitHub Codespaces automatically goes to sleep after ~30 minutes of inactivity.
This project includes a **keep-alive server** that lets you wake the Codespace
on demand and keep it active for **15 minutes** per request.

### How it works

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/wake`   | GET | Wakes the service; resets the 15-minute countdown |
| `/status` | GET | Returns JSON with current state + remaining time |
| `/health` | GET | Simple liveness probe (`{"ok":true}`) |

### Your wake URL

After starting the Codespace, your wake URL will look like this:

```
https://<CODESPACE_NAME>-8080.app.github.dev/wake
```

The exact URL is printed in the terminal when the Codespace starts.

### Usage

1. **Wake the Codespace** – Open the `/wake` URL in a browser (or `curl` it).  
   You'll get a JSON response like:
   ```json
   {
     "status": "awake",
     "message": "✅  Service is active for the next 15m 0s",
     "wake_until": "2025-01-01T12:15:00",
     "remaining_seconds": 900
   }
   ```
2. **Connect your proxy client** – The VLESS proxy on port 443 is ready to use.
3. **After 15 minutes** – The Codespace becomes idle again and may sleep.
   Just hit `/wake` again whenever you need it.

### Tips

- Bookmark your `/wake` URL for quick access.
- You can also set up a phone shortcut or browser bookmark that pings `/wake`
  before connecting your VPN/proxy client.
- `/wake` resets the 15-minute timer on every hit, so repeated pings keep it alive longer.
