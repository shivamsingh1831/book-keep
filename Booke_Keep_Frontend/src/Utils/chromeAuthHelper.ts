/**
 * Chrome Identity API helper for OAuth authentication in Chrome extensions
 * This replaces Auth0's loginWithPopup which doesn't work in Chrome extensions
 */

interface ChromeAuthConfig {
  domain: string;
  clientId: string;
  connection?: string;
  prompt?: string;
}

interface AuthResult {
  code: string;
  state: string;
}

/**
 * Initiates OAuth flow using Chrome Identity API
 * @param config - Auth0 configuration
 * @returns Authorization code from OAuth callback
 */
export const launchChromeAuthFlow = async (
  config: ChromeAuthConfig
): Promise<AuthResult> => {
  return new Promise((resolve, reject) => {
    // Check if chrome.identity is available
    if (!chrome?.identity?.launchWebAuthFlow) {
      reject(new Error('Chrome Identity API not available'));
      return;
    }

    // Generate random state for CSRF protection
    const state = generateRandomString(32);
    // Build Auth0 authorization URL
    const authUrl = buildAuthUrl(config, state);

    // Launch OAuth flow in new window
    chrome.identity.launchWebAuthFlow(
      {
        url: authUrl,
        interactive: true,
      },
      (redirectUrl?: string) => {
        // Check for errors
        if (chrome.runtime.lastError) {
          reject(new Error(chrome.runtime.lastError.message));
          return;
        }

        if (!redirectUrl) {
          reject(new Error('No redirect URL received'));
          return;
        }

        try {
          // Parse the redirect URL to extract code and state
          const params = parseRedirectUrl(redirectUrl);
          // Verify state matches
          if (params.state !== state) {
            reject(new Error('State mismatch - possible CSRF attack'));
            return;
          }

          resolve(params);
        } catch (error) {
          reject(error);
        }
      }
    );
  });
};

/**
 * Exchange authorization code for tokens
 * @param code - Authorization code from OAuth callback
 * @param config - Auth0 configuration
 * @returns ID token and access token
 */
export const exchangeCodeForTokens = async (
  code: string,
  config: ChromeAuthConfig
): Promise<{ idToken: string; accessToken: string }> => {
  const tokenUrl = `https://${config.domain}/oauth/token`;
  
  const requestBody = {
    grant_type: 'authorization_code',
    client_id: config.clientId,
    code,
    redirect_uri: chrome.identity.getRedirectURL(),
  };
  
  const response = await fetch(tokenUrl, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(requestBody),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error_description || error.error || 'Token exchange failed');
  }

  const data = await response.json();
  return {
    idToken: data.id_token,
    accessToken: data.access_token,
  };
};

/**
 * Build Auth0 authorization URL
 */
const buildAuthUrl = (config: ChromeAuthConfig, state: string): string => {
  const params = new URLSearchParams({
    client_id: config.clientId,
    response_type: 'code',
    redirect_uri: chrome.identity.getRedirectURL(),
    scope: 'openid profile email',
    state,
  });

  if (config.connection) {
    params.append('connection', config.connection);
  }

  if (config.prompt) {
    params.append('prompt', config.prompt);
  }

  return `https://${config.domain}/authorize?${params.toString()}`;
};

/**
 * Parse redirect URL to extract authorization code and state
 */
const parseRedirectUrl = (redirectUrl: string): AuthResult => {
  const url = new URL(redirectUrl);
  const code = url.searchParams.get('code');
  const state = url.searchParams.get('state');
  const error = url.searchParams.get('error');
  const errorDescription = url.searchParams.get('error_description');

  if (error) {
    throw new Error(errorDescription || error);
  }

  if (!code || !state) {
    throw new Error('Missing code or state in redirect URL');
  }

  return { code, state };
};

/**
 * Generate random string for state parameter
 */
const generateRandomString = (length: number): string => {
  const charset =
    'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
  let result = '';
  const randomValues = new Uint8Array(length);
  crypto.getRandomValues(randomValues);
  for (let i = 0; i < length; i++) {
    result += charset[randomValues[i] % charset.length];
  }
  return result;
};

/**
 * Check if running in Chrome extension context
 */
export const isRunningInExtension = (): boolean => {
  return typeof chrome !== 'undefined' && !!chrome.runtime?.id;
};
