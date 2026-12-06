"""Google Gemini implementation of the AI client."""

import logging
import time
from pathlib import Path

from pydantic import BaseModel, ValidationError

from app.ai import prompts
from app.ai.base import AIError, ChatInput, ClipInput, ReportInput
from app.ai.schemas import ChatDraft, ClipAnalysisDraft, ReportDraft, RosterDraft

log = logging.getLogger(__name__)

FILE_READY_TIMEOUT_SEC = 300
# Google's "overloaded / try again" codes. Waits between attempts, in seconds.
RETRY_CODES = {429, 500, 503, 504}
RETRY_DELAYS_SEC = (2, 5, 10)


class GeminiAI:
    name = "gemini"

    def __init__(self, api_key: str, model: str):
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self.model = model
        self._sleep = time.sleep

    # --- public API ---------------------------------------------------------

    def analyze_clip(self, clip: ClipInput) -> ClipAnalysisDraft:
        uploaded = self._upload(clip.video, clip.mime_type)
        try:
            prompt = prompts.CLIP.format(context=clip.context)
            return self._generate([uploaded, prompt], ClipAnalysisDraft)
        finally:
            self._delete(uploaded.name)

    def build_report(self, report: ReportInput) -> ReportDraft:
        starter_rule = "" if report.has_starters else prompts.NO_STARTERS
        prompt = prompts.REPORT.format(context=report.context, starter_rule=starter_rule)
        return self._generate([prompt], ReportDraft)

    def chat(self, chat: ChatInput) -> ChatDraft:
        lines = [f"{'Coach' if t.role == 'user' else 'You'}: {t.content}" for t in chat.history]
        prompt = prompts.CHAT.format(
            context=chat.context, history="\n".join(lines) or "(none)", message=chat.message
        )
        return self._generate([prompt], ChatDraft)

    def read_roster(self, data: bytes, mime_type: str) -> RosterDraft:
        from google.genai import types

        part = types.Part.from_bytes(data=data, mime_type=mime_type)
        return self._generate([part, prompts.ROSTER], RosterDraft)

    # --- helpers ------------------------------------------------------------

    def _generate[T: BaseModel](self, contents: list, schema: type[T]) -> T:
        from google.genai import types

        config = types.GenerateContentConfig(
            system_instruction=prompts.SYSTEM,
            response_mime_type="application/json",
            response_schema=schema,
        )
        response = self._call_with_retry(contents, config)
        text = response.text or ""
        try:
            return schema.model_validate_json(text)
        except ValidationError as exc:
            log.warning("Gemini returned unexpected output: %s", text[:500])
            raise AIError("Gemini returned an answer in an unexpected format. Try again.") from exc

    def _call_with_retry(self, contents: list, config):
        """Retries when Google says the model is busy; other errors fail at once."""
        attempts = len(RETRY_DELAYS_SEC) + 1
        for attempt in range(1, attempts + 1):
            try:
                return self._client.models.generate_content(
                    model=self.model, contents=contents, config=config
                )
            except Exception as exc:  # network, auth, quota, bad model name...
                code = getattr(exc, "code", None)
                if code in RETRY_CODES and attempt < attempts:
                    delay = RETRY_DELAYS_SEC[attempt - 1]
                    log.warning("Gemini returned %s, retrying in %ss", code, delay)
                    self._sleep(delay)
                    continue
                log.exception("Gemini request failed")
                raise AIError(_friendly(exc, self.model, attempt)) from exc
        raise AssertionError("unreachable")

    def _upload(self, video: Path, mime_type: str):
        from google.genai import types

        try:
            file = self._client.files.upload(file=video, config={"mime_type": mime_type})
            deadline = time.monotonic() + FILE_READY_TIMEOUT_SEC
            while file.state == types.FileState.PROCESSING:
                if time.monotonic() > deadline:
                    raise AIError("Gemini took too long to process the video.")
                time.sleep(2)
                file = self._client.files.get(name=file.name)
        except AIError:
            raise
        except Exception as exc:
            log.exception("Gemini upload failed")
            raise AIError(f"Uploading the clip to Gemini failed: {_short(exc)}") from exc
        if file.state == types.FileState.FAILED:
            self._delete(file.name)
            raise AIError("Gemini could not process this video file.")
        return file

    def _delete(self, name: str | None) -> None:
        if not name:
            return
        try:
            self._client.files.delete(name=name)
        except Exception:  # the file expires on its own; never fail the job over cleanup
            log.warning("Could not delete Gemini file %s", name)


def _friendly(exc: Exception, model: str, attempts: int) -> str:
    code = getattr(exc, "code", None)
    if code in (500, 503, 504):
        return (
            f"Gemini is overloaded right now (tried {attempts} times). This is on Google's side, "
            "not your setup. Wait a few minutes and try again."
        )
    if code == 429:
        return (
            "Gemini's rate limit or quota for your API key was reached. Wait a minute and try "
            "again, or check your quota in Google AI Studio."
        )
    if code in (401, 403):
        return "Gemini rejected the API key. Check GEMINI_API_KEY in backend/.env."
    if code == 404:
        return f"Gemini doesn't recognize the model '{model}'. Check GEMINI_MODEL in backend/.env."
    return f"Gemini request failed: {_short(exc)}"


def _short(exc: Exception) -> str:
    text = str(exc) or exc.__class__.__name__
    return text if len(text) <= 200 else text[:200] + "…"
