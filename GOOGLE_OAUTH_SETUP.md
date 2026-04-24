# Google OAuth Setup Guide

## Status
✅ Google OAuth integration is now installed and configured!

## Quick Start (For Testing/Development)

### Option 1: Use Environment Variables (Recommended)

1. **Get Google OAuth Credentials:**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project
   - Enable "Google+ API"
   - Create OAuth 2.0 credentials (Desktop Application)
   - Download the credentials as JSON

2. **Set Environment Variables in PowerShell:**
   ```powershell
   $env:GOOGLE_CLIENT_ID = "YOUR_CLIENT_ID_HERE.apps.googleusercontent.com"
   $env:GOOGLE_CLIENT_SECRET = "YOUR_CLIENT_SECRET_HERE"
   ```

3. **Or Create a `.env` file** in the project root:
   ```
   GOOGLE_CLIENT_ID=YOUR_CLIENT_ID_HERE.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=YOUR_CLIENT_SECRET_HERE
   ```

4. **Then restart the Flask server**

### Option 2: Direct Configuration

Edit `app.py` and replace lines:
```python
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', 'YOUR_GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET', 'YOUR_GOOGLE_CLIENT_SECRET')
```

With your actual credentials:
```python
GOOGLE_CLIENT_ID = 'YOUR_CLIENT_ID_HERE.apps.googleusercontent.com'
GOOGLE_CLIENT_SECRET = 'YOUR_CLIENT_SECRET_HERE'
```

## How It Works

1. **User clicks "Continue with Google"** button on login page
2. **Redirects to Google login** with OAuth permissions
3. **User grants permission** to access email & profile
4. **System checks if user exists:**
   - **Existing user:** Auto-logs in
   - **New user:** Shows role selection (Student/HR) and creates account
5. **User is logged in** and redirected to their dashboard

## Features

- ✅ No password needed - Google handles authentication
- ✅ Automatic account creation on first login
- ✅ Role selection for new users
- ✅ Secure OAuth 2.0 flow
- ✅ Works with any Google account

## Troubleshooting

### "Google login not configured" Error
- Check that GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET are set correctly
- Verify environment variables or app.py values

### Redirect URI Mismatch
- Make sure your Google OAuth credentials allow `http://localhost:5000/auth/google/callback`
- In Google Cloud Console, add this to Authorized redirect URIs

### Still Getting Errors?
- Check browser console (F12) for JavaScript errors
- Check Flask console output for detailed error messages
- Restart the Flask server after changing credentials

## Testing Without Google Credentials

For demonstration, the system will show a helpful error message if credentials aren't set, but you can still:
1. Use regular email/password login
2. Create test accounts manually

## Next Steps

1. Get your Google OAuth credentials from [Google Cloud Console](https://console.cloud.google.com/)
2. Set the environment variables or update app.py
3. Restart Flask server
4. Click "Continue with Google" - it should work!

## Need Help?

The Google button will now:
- ✅ Work if credentials are set up
- ✅ Show helpful error messages if not configured
- ✅ Not break the regular email/password login
