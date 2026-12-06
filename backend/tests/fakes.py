"""A controllable fake AI client for tests."""

from app.ai.base import AIError, ChatInput, ClipInput, ReportInput
from app.ai.demo import DemoAI
from app.ai.schemas import ChatDraft, ClipAnalysisDraft, ReportDraft, RosterDraft


class FakeAI:
    name = "fake"

    def __init__(self):
        self._demo = DemoAI()
        self.fail_clips = False
        self.fail_report = False
        self.report: ReportDraft | None = None
        self.chat_reply: ChatDraft | None = None
        self.calls: list[str] = []
        self.last_report_input: ReportInput | None = None

    def analyze_clip(self, clip: ClipInput) -> ClipAnalysisDraft:
        self.calls.append("clip")
        assert clip.video.exists(), "the video must exist while it is analyzed"
        if self.fail_clips:
            raise AIError("fake clip failure")
        return self._demo.analyze_clip(clip)

    def build_report(self, report: ReportInput) -> ReportDraft:
        self.calls.append("report")
        self.last_report_input = report
        if self.fail_report:
            raise AIError("fake report failure")
        return self.report or self._demo.build_report(report)

    def chat(self, chat: ChatInput) -> ChatDraft:
        self.calls.append("chat")
        return self.chat_reply or self._demo.chat(chat)

    def read_roster(self, data: bytes, mime_type: str) -> RosterDraft:
        self.calls.append("roster")
        return self._demo.read_roster(data, mime_type)
