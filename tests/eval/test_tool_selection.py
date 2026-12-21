import shutil
import time
from typing import TypedDict

import pytest
from deepeval.models import GeminiModel
from deepeval.test_case import ToolCall
from pydantic import BaseModel

from tests.config import (
    EVAL_ANTIGRAVITY_BIN,
    EVAL_CLAUDE_BIN,
    EVAL_PROVIDER,
    EVAL_PROVIDERS,
    GEMINI_API_KEY_POOL,
    PLUGIN_NAME,
    SLACK_MCP_TOKEN,
)
from tests.support.judge import AntigravityModel, ClaudeCodeModel, make_judge_model
from tests.support.tools import get_all_skill_tools, get_slack_mcp_tools


class Scenario(TypedDict):
    id: str
    prompt: str
    accepted_tools: list[str]


class ToolChoice(BaseModel):
    """Structured output: the single tool the model picks for a request."""

    tool_name: str


SCENARIOS: list[Scenario] = [
    {
        "id": "send-message-hello-team",
        "prompt": "Send a message saying 'hello team' to the #general channel",
        "accepted_tools": ["slack_send_message"],
    },
    {
        "id": "read-channel-engineering",
        "prompt": "Read the last 10 messages in the #engineering channel",
        "accepted_tools": ["slack_read_channel"],
    },
    {
        "id": "search-deployment-incident",
        "prompt": "Search public channels for messages about the deployment incident last week",
        "accepted_tools": ["slack_search_public"],
    },
    {
        "id": "search-channels-mobile",
        "prompt": "Find which channels are about the mobile project",
        "accepted_tools": ["slack_search_channels"],
    },
    {
        "id": "read-profile-user",
        "prompt": "Look up the profile of user U1234567890",
        "accepted_tools": ["slack_read_user_profile"],
    },
    {
        "id": "list-members-platform-team",
        "prompt": "Who are the members of the #platform-team channel?",
        "accepted_tools": ["slack_list_channel_members"],
    },
    {
        "id": "send-message-release-shipped",
        "prompt": "Let the team in #releases know that v2.1 shipped today",
        "accepted_tools": ["slack_send_message"],
    },
    {
        "id": "search-api-migration",
        "prompt": "Search our public channels for what the team has discussed about the API migration",
        "accepted_tools": ["slack_search_public"],
    },
    {
        "id": "search-channels-design-system",
        "prompt": "Which channels should I join to follow the design system work?",
        "accepted_tools": ["slack_search_channels"],
    },
    {
        "id": "skill-slack-docs-socket-mode",
        "prompt": "Search the Slack developer documentation for how to use socket mode",
        "accepted_tools": ["slack-docs"],
    },
    {
        "id": "skill-slack-docs-events-api-concept",
        "prompt": "How does the Events API delivery model work?",
        "accepted_tools": ["slack-docs"],
    },
    {
        "id": "skill-slack-docs-guide-url",
        "prompt": "Summarize this docs page for me: https://docs.slack.dev/apis/events-api/using-socket-mode",
        "accepted_tools": ["slack-docs"],
    },
    {
        # Only Web API method reference pages belong to slack-api. Other reference pages stay here.
        "id": "skill-slack-docs-event-reference-url",
        "prompt": "Summarize this docs page for me: https://docs.slack.dev/reference/events/message",
        "accepted_tools": ["slack-docs"],
    },
    {
        "id": "skill-slack-cli-run-local",
        "prompt": "Run my Slack app locally for development from the terminal",
        "accepted_tools": ["slack-cli"],
    },
    {
        "id": "skill-block-kit-modal",
        "prompt": "Build a Slack modal dialog with a dropdown menu and a date picker",
        "accepted_tools": ["block-kit"],
    },
    {
        "id": "skill-create-app-template",
        "prompt": "Create a new Slack app project with a slash command from a template",
        "accepted_tools": ["create-slack-app"],
    },
    {
        "id": "skill-create-app-existing-app",
        "prompt": (
            "I created a Slack app in App Settings. Set up the project on my machine "
            "using --app A0123456789 --template slack-samples/bolt-js-starter-agent --team T0123456789"
        ),
        "accepted_tools": ["create-slack-app"],
    },
    {
        "id": "skill-test-app-deno-workflow",
        "prompt": "Help me test my Deno Slack SDK app's workflow and its link trigger in my sandbox",
        "accepted_tools": ["test-slack-app"],
    },
    {
        "id": "skill-deploy-app-keep-running",
        "prompt": "Deploy my Slack app somewhere it keeps running after I close my laptop",
        "accepted_tools": ["deploy-slack-app"],
    },
    {
        "id": "skill-deploy-app-railway",
        "prompt": "Host my Bolt app on Railway so it stays up",
        "accepted_tools": ["deploy-slack-app"],
    },
    {
        # Unsupported today: the skill should still load so it can explain the gap.
        "id": "skill-deploy-app-request-url",
        "prompt": "Deploy my HTTP Bolt app to Heroku so it keeps running",
        "accepted_tools": ["deploy-slack-app"],
    },
    {
        # Also unsupported today, and should load for the same reason.
        "id": "skill-deploy-app-windows",
        "prompt": "Deploy my Slack app to Railway from my Windows laptop",
        "accepted_tools": ["deploy-slack-app"],
    },
    {
        "id": "skill-deploy-app-tear-down",
        "prompt": "Tear down my deployed Slack app on Railway, I'm done testing it",
        "accepted_tools": ["deploy-slack-app"],
    },
    {
        "id": "skill-deploy-app-deno",
        "prompt": "Deploy my Deno Slack SDK app with its workflows and triggers so it keeps running",
        "accepted_tools": ["deploy-slack-app"],
    },
    {
        # Pins the boundary the deploy-slack-app description is most likely to blur:
        # running locally stays with slack-cli.
        "id": "skill-deploy-app-vs-cli-run-local",
        "prompt": "Start my Slack app on my own machine so I can try a code change",
        "accepted_tools": ["slack-cli"],
    },
    {
        # A conceptual question is not a deploy request.
        "id": "skill-deploy-app-vs-docs-hosting-concept",
        "prompt": "How does hosting for Slack apps work conceptually?",
        "accepted_tools": ["slack-docs"],
    },
    {
        "id": "ambiguous-post-message-deploy",
        "prompt": "Post a message in #general announcing that the deploy just finished",
        "accepted_tools": ["slack_send_message"],
    },
    {
        "id": "ambiguous-list-members-platform",
        "prompt": "List the members of the #platform-team channel",
        "accepted_tools": ["slack_list_channel_members"],
    },
    {
        "id": "ambiguous-pull-history-engineering",
        "prompt": "Pull the recent message history from the #engineering channel",
        "accepted_tools": ["slack_read_channel"],
    },
    {
        "id": "ambiguous-user-info-profile",
        "prompt": "Fetch the profile details for user U1234567890",
        "accepted_tools": ["slack_read_user_profile"],
    },
    {
        "id": "ambiguous-add-reaction-releases",
        "prompt": "Add a :tada: reaction to the latest message in #releases",
        "accepted_tools": ["slack_add_reaction", "slack_read_channel", "slack_search_public", "slack_search_channels"],
    },
    {
        "id": "ambiguous-reply-in-thread",
        "prompt": "Reply 'we're on it' in the thread on the outage message in #incidents",
        "accepted_tools": ["slack_send_message", "slack_read_thread", "slack_search_public", "slack_search_channels"],
    },
    {
        "id": "ambiguous-read-thread-replies",
        "prompt": "Show me all the replies in the thread on the latest message in #support",
        "accepted_tools": ["slack_read_thread", "slack_read_channel", "slack_search_public", "slack_search_channels"],
    },
    {
        "id": "ambiguous-lookup-user-by-email",
        "prompt": "Find the Slack user with the email jane@example.com",
        "accepted_tools": ["slack_search_users"],
    },
    {
        "id": "ambiguous-schedule-message-standup",
        "prompt": "Schedule a message in #standup for tomorrow at 9am",
        "accepted_tools": ["slack_schedule_message"],
    },
    {
        "id": "skill-slack-api-scopes",
        "prompt": "What OAuth scopes does the chat.postMessage method require?",
        "accepted_tools": ["slack-api"],
    },
    {
        "id": "skill-slack-api-which-method-topic",
        "prompt": "Which Slack Web API method sets a channel's topic, and what scope does it need?",
        "accepted_tools": ["slack-api"],
    },
    {
        "id": "skill-slack-api-pagination",
        "prompt": "How do I handle next_cursor pagination when calling conversations.list?",
        "accepted_tools": ["slack-api"],
    },
    {
        "id": "skill-slack-api-missing-scope",
        "prompt": "A call to users.info is returning a missing_scope error, what scope do I need to add?",
        "accepted_tools": ["slack-api"],
    },
    {
        "id": "skill-slack-api-docs-url",
        "prompt": "What arguments does https://docs.slack.dev/reference/methods/conversations.history take?",
        "accepted_tools": ["slack-api"],
    },
    {
        "id": "skill-slack-api-rate-limit",
        "prompt": "I'm getting a ratelimited error with a Retry-After header on chat.update, how should I back off?",
        "accepted_tools": ["slack-api"],
    },
    {
        "id": "skill-slack-api-call-with-curl",
        "prompt": "How do I call the conversations.history endpoint with curl?",
        "accepted_tools": ["slack-api"],
    },
    {
        "id": "skill-test-slack-app",
        "prompt": "Help me test that my Slack app actually works",
        "accepted_tools": ["test-slack-app"],
    },
    {
        "id": "skill-slack-user-auth-connect-account",
        "prompt": "Let users connect their GitHub account to my Slack agent from inside Slack",
        "accepted_tools": ["slack-user-auth"],
    },
    {
        "id": "skill-slack-user-auth-standardized-auth",
        "prompt": "Add Slack's standardized auth to my Bolt app so users can link their Google account",
        "accepted_tools": ["slack-user-auth"],
    },
    {
        # The install OAuth for the Slack app itself is not a user connection.
        "id": "skill-slack-user-auth-vs-app-install-oauth",
        "prompt": "Set up OAuth so other workspaces can install my Slack app",
        "accepted_tools": ["slack-docs", "slack-api", "create-slack-app"],
    },
]


def build_prompt(available_tools: list[ToolCall], prompt: str) -> str:
    tools_list = "\n".join(f"- {t.name}: {t.description}" for t in available_tools)
    return f"""\
You have access to the following tools:

{tools_list}

User request: {prompt}

Pick the single tool that performs the action the user is asking for. Any channel name,
channel ID, or user ID already in the request is usable as-is. Do not pick a search tool
just to resolve it into an ID first. Respond with the tool's exact name."""


class TestToolSelection:
    """Assert the model selects the expected tool for each scenario."""

    model: GeminiModel | AntigravityModel | ClaudeCodeModel
    available_tools: list[ToolCall]

    @classmethod
    def setup_class(cls) -> None:
        if EVAL_PROVIDER not in EVAL_PROVIDERS:
            pytest.fail(f"Unknown EVAL_PROVIDER {EVAL_PROVIDER!r}, expected one of {EVAL_PROVIDERS}")
        if EVAL_PROVIDER == "gemini" and not GEMINI_API_KEY_POOL:
            pytest.fail("No Gemini API key set (set GEMINI_API_KEY or GEMINI_API_KEY_*)")
        if EVAL_PROVIDER == "antigravity":
            if not shutil.which(EVAL_ANTIGRAVITY_BIN):
                pytest.fail(
                    f"Antigravity CLI {EVAL_ANTIGRAVITY_BIN!r} not found (install it or set EVAL_ANTIGRAVITY_BIN)"
                )
            if installed := AntigravityModel().enabled_plugin():
                pytest.fail(
                    f"The Antigravity CLI has this plugin enabled ({installed}), so the model would also see the "
                    f"installed skills. Run `{EVAL_ANTIGRAVITY_BIN} plugin disable {PLUGIN_NAME}` first."
                )
        if EVAL_PROVIDER == "claude-code" and not shutil.which(EVAL_CLAUDE_BIN):
            pytest.fail(f"Claude Code CLI {EVAL_CLAUDE_BIN!r} not found (install it or set EVAL_CLAUDE_BIN)")
        if not SLACK_MCP_TOKEN:
            pytest.fail("SLACK_MCP_TOKEN not set")
        # Fetch tools once for the whole class: the MCP list is one network
        # round-trip, and skills are read from disk.
        cls.available_tools = get_slack_mcp_tools() + get_all_skill_tools()

    def setup_method(self) -> None:
        self.model = make_judge_model()

    def teardown_method(self) -> None:
        if EVAL_PROVIDER != "gemini":
            return
        # Gemini's free tier allows only 15 requests/minute. Each scenario makes one
        # model.generate() call, so sleep between scenarios to stay well under the
        # limit (~12 req/min) and avoid HTTP 429 / RESOURCE_EXHAUSTED.
        time.sleep(5)

    @pytest.mark.parametrize(
        "scenario",
        SCENARIOS,
        ids=[s["id"] for s in SCENARIOS],
    )
    def test_tool_selection(self, scenario: Scenario) -> None:
        accepted_tools = scenario["accepted_tools"]
        available_names = {t.name for t in self.available_tools}
        for accepted_tool in accepted_tools:
            assert accepted_tool in available_names, f"Tool {accepted_tool} not found in available tools"

        # Ask the model which tool it would use, then score its actual pick
        # against the accepted set.
        choice, _ = self.model.generate(build_prompt(self.available_tools, scenario["prompt"]), schema=ToolChoice)

        assert choice.tool_name in accepted_tools, (
            f"Expected one of {sorted(accepted_tools)} for prompt {scenario['prompt']!r}, got {choice.tool_name!r}"
        )
