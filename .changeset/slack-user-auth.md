---
"slack": minor
---

Add the slack-user-auth skill: let each user connect their account on another service, like GitHub or Google, to a Slack app or agent with Slack's [standardized app authentication](https://docs.slack.dev/authentication/standardized-auth). The agent enables `features.user_connections` in the manifest, builds the provider for `apps.user.connection.requestAuth` and the `auth_provider` block, adds the `user_connection` and `user_connection_status_requested` listeners, and carries the Slack user through the service's OAuth flow in a signed `state` before reporting the user's connection status to Slack.
