# CodeRecall email setup

The current account update includes email diagnostics. Use the existing MongoDB account setup and keep the working email settings when upgrading.

## Send login codes through Gmail

1. Open the existing `backend/.env` in VS Code. If missing, run `python start.py` once to create it. Stop the server with Ctrl+C.
2. Change just the six entries below. Use the Gmail account that will send codes for both address fields. Keep one line per setting and leave the rest of the file intact.

```dotenv
OTP_MODE=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_FROM=your-sender@gmail.com
SMTP_USER=your-sender@gmail.com
SMTP_PASSWORD=
```

3. Sign into the sender's account at [Google App Passwords](https://myaccount.google.com/apppasswords). With 2-Step Verification enabled, create an app password named CodeRecall. Paste the 16 characters after `SMTP_PASSWORD=` without spaces. Keep passwords, OTPs and OAuth secrets private. Use only the app password in this field.
4. Save the file, run `python start.py` in the folder containing the launcher, open [CodeRecall](http://127.0.0.1:8000/) and click **Send verification code** on the login page. Sign out first if needed. Wait 60 seconds between requests. Check the recipient's Inbox and Spam. The code expires in five minutes.

## Optional diagnostics

Double-click `Check-Email.cmd` after the first launch has installed dependencies. It checks local settings without displaying credentials, contacting Google or sending a message. It cannot validate the actual password or Google Cloud permissions. Restart the app to see more specific messages for common delivery and Google errors.

If console mode persists, check that you edited `backend/.env` in the project you launched. Check for a hidden .txt extension, duplicate OTP_MODE entries and a terminal variable overriding your changes.

## Connect Gmail for invitations

Use this after signing in. The sender for OTPs can be different from the person signing in. Connect the inbox of the person who signed in.

- Enable the [Gmail API](https://console.cloud.google.com/apis/library/gmail.googleapis.com) in the project that owns the OAuth Web client. If testing, add the sign-in address under [Audience](https://console.cloud.google.com/auth/audience) → Test users.
- Use `http://127.0.0.1:8000/` including the final slash for the authorized redirect URI and GMAIL_REDIRECT_URI. Start the app from this address.
- Check GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET and GMAIL_ENCRYPTION_KEY in the same backend environment file. Keep your existing working encryption key. See README.md for initial key generation. If a secret was shared, create a new secret in [Clients](https://console.cloud.google.com/auth/clients), update GOOGLE_CLIENT_SECRET, restart and disable the exposed one once migrated.
- Under Opportunities allow invitation checks and choose Connect Gmail, select the account used for CodeRecall login and grant Gmail read access. The app requests gmail.readonly. The Gmail profile lookup confirms that the address matches.
