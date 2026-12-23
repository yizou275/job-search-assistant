"""The Claude API call. Credentials come from the environment or `ant auth login`."""

import os

import anthropic
from pydantic import ValidationError

from .schemas import JobAssessment

MODEL = os.environ.get("ASSISTANT_MODEL", "claude-opus-5-5")
AUTH_HELP = "Run `ant auth login`, or set ANTHROPIC_API_KEY, then restart the backend."


class AnalysisError(Exception):
    """The model could not produce an assessment. The message is safe to show."""


def _client() -> anthropic.Anthropic:
    return anthropic.Anthropic(timeout=120)


def request_assessment(system: str, user: str) -> tuple[JobAssessment, str]:
    """Return (assessment, model that answered)."""
    try:
        response = _client().beta.messages.parse(
            model=MODEL,
            max_tokens=16000,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_format=JobAssessment,
            output_config={"effort": "medium"},
            # If a safety classifier declines, the API retries on another model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except TypeError as error:
        if "authentication" not in str(error):
            raise
        raise AnalysisError(f"No Claude API credentials found. {AUTH_HELP}") from error
    except anthropic.AuthenticationError as error:
        raise AnalysisError(f"Claude API authentication failed. {AUTH_HELP}") from error
    except anthropic.PermissionDeniedError as error:
        raise AnalysisError(f"This account is not allowed to use {MODEL}.") from error
    except anthropic.NotFoundError as error:
        raise AnalysisError(f"Model {MODEL} was not found. Check ASSISTANT_MODEL.") from error
    except anthropic.RateLimitError as error:
        raise AnalysisError("Claude API rate limit reached. Wait a minute and retry.") from error
    except anthropic.APIStatusError as error:
        # Includes "credit balance is too low".
        raise AnalysisError(f"Claude API error {error.status_code}: {error.message}") from error
    except anthropic.APIConnectionError as error:
        raise AnalysisError("Could not connect to the Claude API. Check your network.") from error
    except anthropic.AnthropicError as error:
        # For example, an expired or unreadable `ant auth login` profile.
        raise AnalysisError(f"Claude client error. {AUTH_HELP}") from error
    except (ValidationError, ValueError) as error:
        # Do not include the details: they contain the model output.
        raise AnalysisError("The model's answer did not match the expected format. Retry.") from error

    if response.stop_reason == "refusal":
        raise AnalysisError("The model declined to analyze this text.")
    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise AnalysisError(f"The model's answer was incomplete ({response.stop_reason}). Retry.")
    return response.parsed_output, response.model
