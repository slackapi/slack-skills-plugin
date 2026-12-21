---
name: slack-user-auth
description: "Use when a Slack app or agent needs each user to connect or link their own third-party account (GitHub, Google, Jira, an in-house service) with OAuth or SSO, or when adding Slack standardized auth: user connections, the Connect modal, the `auth_provider` block, `apps.user.connection.*` methods, or the `user_connection` and `user_connection_status_requested` events. Not for installing the Slack app or Slack tokens and scopes (the `slack-api` and `slack-docs` skills)."
argument-hint: "[provider name]"
---

# Slack User Connections (Standardized Auth)

Help the developer let each Slack user connect their account on another service to a Slack app or agent, using Slack's **standardized app authentication**. Slack owns the connection UI: the Connect modal, the **Connect** and **Manage** controls on the app's profile, and the `auth_provider` block in modals and Home tabs. The app owns everything behind it: the OAuth or SSO flow with its service, storing each user's tokens, and telling Slack whether each user is connected.

The live guide is the source of truth, since this feature is new and its fields can change. Fetch both pages before writing code (the `slack-docs` skill covers fetching docs as markdown):

- `https://docs.slack.dev/authentication/standardized-auth.md`, the guide
- `https://docs.slack.dev/reference/block-kit/blocks/auth-provider-block.md`, the `auth_provider` block

Slack's own working samples show every listener in one file: `authentication/standardized-auth` in `slack-samples/bolt-js-examples`, `slack-samples/bolt-python-examples`, and `slack-samples/bolt-java-examples`. Their one-click Connect stands in for a real login, so use them for the Slack side and Step 5 below for the OAuth side.

If `$0` is provided, it names the provider (for example `github`): use it for the provider's `value` and display name in Step 3.

> **Critical rules:**
>
> - Subscribe to both `user_connection` and `user_connection_status_requested` whenever `features.user_connections` is enabled. Slack won't save the manifest otherwise.
> - Answer a `user_connection` event (subtype `connect`) by calling `apps.user.connection.requestAuth` with its `trigger_id` straight away. The trigger expires after 3 seconds, so build the provider from local data and do slow work afterwards.
> - Carry the Slack user through the OAuth redirect in a signed, short-lived `state`, and attach the new tokens to the user named in the verified `state`, never to a user ID read from an unsigned query parameter.
> - Tell Slack about every change in a user's connection: after the OAuth callback, after a disconnect, and when the connection changes outside Slack (the user revoked access on the service, or a refresh token stopped working).

> **DO NOT rules:**
>
> - DO NOT use this skill for the OAuth flow that installs the Slack app, or for Slack bot and user tokens. That is Slack's own OAuth, covered by the `slack-api` and `slack-docs` skills.
> - DO NOT build a Connect button or modal out of ordinary buttons for a provider that Slack's UI can show. Use `requestAuth` and the `auth_provider` block, so the user sees the same status everywhere in Slack.
> - DO NOT treat an `auth_provider_connect` action as proof the user started connecting. Slack can open `auth_url` directly and send no action at all.
> - DO NOT put block-only fields (`type`, `block_id`, `fallback`) in `primary_provider`. It is a provider object, not a block.
> - DO NOT ask the developer to paste the service's client secret into the conversation, and never log or print a user's access or refresh token. Read secrets from environment variables.

---

## Step 1: Check the App, SDK, and Provider

1. Find the app's language and framework from the project (`package.json` with `@slack/bolt`, `pyproject.toml` or `requirements.txt` with `slack_bolt`, or a Java build file). If there is no app yet, create one first with the `create-slack-app` skill.
2. Check the installed Slack SDK, since older clients have no `apps.user.connection` methods: `@slack/web-api` 8.3.0 or later and `@slack/types` 3.3.0 or later (`npm ls @slack/web-api @slack/types`), `slack_sdk` 3.46.0 or later (`pip show slack_sdk`), or the Java Slack SDK 1.53.0 or later. Bolt brings its own copy, so check the copy it resolves. Upgrade before writing code, and confirm the minimums against the guide.
3. If the project's manifest lives in the repo and the Slack CLI applies it, the CLI must be newer than v4.10.0: older versions drop `features.user_connections` from the manifest they send. Load the `slack-cli` skill and follow its **Step 1: Detect the Slack CLI** to resolve the command, then check `SLACK_CMD version` and suggest `SLACK_CMD upgrade` if it is too old.
4. Gather what the provider needs, and ask the developer for anything the project doesn't already say:
   - a stable provider `value` (for example `github`) and the display name users see
   - the service's OAuth authorize URL, token URL, client ID, and the scopes to request
   - a public HTTPS URL for the OAuth callback. A Socket Mode app still needs one, because the service's browser redirect can't reach a socket.
   - where tokens will be stored. Keep them server-side, keyed by the Slack user ID, and by team or enterprise ID too when the app is installed in more than one workspace.

---

## Step 2: Enable User Connections in the Manifest

Merge these keys into the app's existing manifest rather than replacing it:

```json
{
  "features": {
    "user_connections": {
      "is_enabled": true,
      "auth_hosts": ["auth.example.com"]
    }
  },
  "settings": {
    "event_subscriptions": {
      "bot_events": ["user_connection", "user_connection_status_requested"]
    },
    "interactivity": {
      "is_enabled": true
    }
  }
}
```

- `auth_hosts` lists the host of every `auth_url` and `disconnect_url` the app hands Slack, and needs at least one entry. Use the host of the app's own login route (Step 5) or the service's authorize page, whichever `auth_url` points at.
- Keep any events, scopes, and settings already in the manifest. Slack delivers the button clicks as interactivity, so a Socket Mode app keeps `socket_mode_enabled: true`, and an HTTP app needs an interactivity request URL.
- Apply the manifest the way the project already does: `SLACK_CMD run` or `SLACK_CMD deploy` for a CLI project, or the manifest editor in App Settings (`https://api.slack.com/apps`). Reinstall the app if Slack asks.

---

## Step 3: Build the Provider Object

Write one function that returns the provider for a user. `requestAuth` takes it as `primary_provider`, and the `auth_provider` block is the same object with `type` added, so both always show the same status. Check field names against the guide; the common ones are:

| Field | When | What it holds |
|-------|------|---------------|
| `value` | always | The stable provider ID. Clicks arrive with it in `actions[0].value`. |
| `name` | always | A `plain_text` object with the display name. |
| `is_connected` | always | Whether this user is connected now. |
| `description` | optional | A `plain_text` object saying what connecting unlocks. |
| `auth_url` | not connected | The URL Slack opens on **Connect**. Build it per user, with that user's signed `state` (Step 5). |
| `connected_identity` | connected | A `plain_text` object naming the account, such as the user's login on the service. |
| `disconnect_url` | optional | A URL Slack opens on **Disconnect**, if the service has its own revoke page. |

```js
const PROVIDER_VALUE = "github";

function provider(userId) {
  const connection = connections.get(userId); // the app's own token store
  const github = {
    value: PROVIDER_VALUE,
    name: { type: "plain_text", text: "GitHub" },
    description: { type: "plain_text", text: "Open issues and review pull requests from Slack." },
    is_connected: Boolean(connection),
  };
  if (connection) {
    github.connected_identity = { type: "plain_text", text: connection.login };
  } else {
    github.auth_url = loginUrl(userId); // signed state, see Step 5
  }
  return github;
}
```

To show it on a Home tab or in a modal, add the block: `{ type: "auth_provider", ...provider(userId) }` in JavaScript, or `AuthProviderBlock(**provider(user_id))` from `slack_sdk.models.blocks` in Python. For the surrounding layout, use the `block-kit` skill.

---

## Step 4: Handle the Events and Actions

Every app with user connections needs these four listeners. JavaScript is shown; the Python sample uses the same event and action names with `client.apps_user_connection_requestAuth` and `client.apps_user_connection_update`.

```js
// Connect or Manage on the app's profile: open Slack's Connect modal within 3 seconds.
app.event("user_connection", async ({ client, event }) => {
  if (event.subtype === "connect") {
    await client.apps.user.connection.requestAuth({
      trigger_id: event.trigger_id,
      primary_provider: provider(event.user),
    });
  }
});

// Slack asks about a user it has no status for yet.
app.event("user_connection_status_requested", async ({ client, event }) => {
  const status = connections.get(event.user) ? "connected" : "disconnected";
  await client.apps.user.connection.update({ user_id: event.user, status });
});

// Connect: Slack opens auth_url itself, so only acknowledge.
app.action({ type: "block_actions", action_id: "auth_provider_connect" }, async ({ ack }) => {
  await ack();
});

// Disconnect: revoke, forget the tokens, and report the new status.
app.action({ type: "block_actions", action_id: "auth_provider_disconnect" }, async ({ ack, action, body, client }) => {
  await ack();
  if (action.type !== "button" || action.value !== PROVIDER_VALUE) return;
  await connections.revokeAndDelete(body.user.id); // call the service's revoke endpoint if it has one
  await client.apps.user.connection.requestAuth({
    user_id: body.user.id,
    primary_provider: provider(body.user.id),
  });
});
```

- The action IDs `auth_provider_connect` and `auth_provider_disconnect` are fixed by Slack, and the provider's `value` arrives in `actions[0].value`. Check it when the app has more than one provider.
- If the provider has no `auth_url`, handle the Connect click like any Block Kit action and open the app's own UI with the payload's `trigger_id` (for example `views.push`) within 3 seconds.
- If the block has an overflow accessory, a Disconnect chosen from it arrives on the overflow's own `action_id` with `selected_option.value` set to `auth_provider_disconnect` and no provider value. Handle that case too.
- Republish the Home tab after a change if it shows the `auth_provider` block.

---

## Step 5: Run the OAuth Flow and Report the Result

The OAuth exchange with the service is the app's own HTTP code: a login route that `auth_url` points at, and a callback route the service redirects back to. Use the framework's usual way to serve routes (Bolt for JavaScript's `customRoutes`, or a small web app next to a Bolt for Python app), and check that it works with the app's receiver.

1. **Login route.** Read the signed `state` from the URL, verify it, and redirect the browser to the service's authorize URL with the client ID, scopes, redirect URI, and that `state`.
2. **`state`.** Sign a short-lived token (a few minutes) that carries the Slack user ID, and the team ID if the app spans workspaces, with an HMAC key the app keeps secret, or store a random nonce server-side that maps to the user. A token that only proves it hasn't expired is not enough: the callback must learn _which_ Slack user started the flow from the `state` itself.
3. **Callback route.** Verify the `state`'s signature and expiry, exchange the `code` for tokens at the service's token URL, look up the account name for `connected_identity`, and store the tokens for the user from the verified `state`. Make the handler safe to run twice for the same `state`.
4. **Report it.** Call `apps.user.connection.requestAuth` with `user_id` and the updated provider. That records the user as connected and refreshes the Connect modal if it is still open. Then show the user a page that says they can return to Slack.

When a connection changes without the user acting in Slack, such as a revoked grant or a refresh token the service rejects, call `apps.user.connection.update` with the user's `user_id` and `status: "disconnected"`, or `apps.user.connection.bulkUpdate` for many users at once. Read each method's page for its full arguments and other statuses with the `slack-api` skill.

---

## Step 6: Test the Connection

Run the app (the `slack-cli` skill covers `slack run`), or hand off to the `test-slack-app` skill for a guided check, then walk the developer through:

1. Open the app's profile in Slack and choose **Connect**. The Connect modal should open; if it doesn't, the `user_connection` listener missed its 3 seconds or the manifest lacks the event.
2. Connect, sign in to the service, and return to Slack. The modal and any `auth_provider` block should show the account from `connected_identity`.
3. Choose **Disconnect** and confirm the status flips back and the stored tokens are gone.

If a call fails, read its `error` against the method's errors table with the `slack-api` skill. An unknown method error on an `apps.user.connection` call usually means the SDK or the app's manifest is out of date (Step 1 and Step 2).

---

## Notes

- **Scope:** this skill owns connecting a user's account on another service through Slack's standardized auth: the manifest keys, the provider object, the four listeners, the OAuth callback, and status reporting. Slack's own app install OAuth and tokens belong to the `slack-api` and `slack-docs` skills, Block Kit layouts to the `block-kit` skill, and running the app to the `slack-cli` skill.
