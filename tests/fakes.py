"""Stateful fakes of the Google API clients and of the MCP request context.

Mocked results - never presented as real Google evidence (PRD NFR-8)."""

from __future__ import annotations

import base64
from types import SimpleNamespace

import httplib2
from googleapiclient.errors import HttpError


class Req:
    def __init__(self, fn):
        self.fn = fn

    def execute(self):
        return self.fn()


class FakeCalendar:
    def __init__(self, busy=()):
        self.items, self.busy, self.calls, self.fail_inserts = [], list(busy), [], set()

    def events(self):
        return self

    def freebusy(self):
        return SimpleNamespace(query=self._freebusy)

    def list(self, **kw):
        self.calls.append(("events.list", kw))

        def run():
            items = self.items
            if "privateExtendedProperty" in kw:
                k, v = kw["privateExtendedProperty"].split("=", 1)
                items = [i for i in items if i["extendedProperties"]["private"].get(k) == v]
            if "timeMin" in kw:
                items = [i for i in items if i["end"]["dateTime"] > kw["timeMin"]
                         and i["start"]["dateTime"] < kw["timeMax"]]
            return {"items": items[: kw.get("maxResults", 250)]}
        return Req(run)

    def insert(self, calendarId, body):
        self.calls.append(("events.insert", body))
        n = sum(1 for c in self.calls if c[0] == "events.insert")

        def run():
            if n in self.fail_inserts:
                raise HttpError(httplib2.Response({"status": 503}), b"backend error")
            item = {**body, "id": f"ev{len(self.items) + 1}", "htmlLink": "https://calendar.test/ev"}
            self.items.append(item)
            return item
        return Req(run)

    def _freebusy(self, body):
        self.calls.append(("freebusy.query", body))
        mine = [(i["start"]["dateTime"], i["end"]["dateTime"]) for i in self.items]
        busy = [{"start": s, "end": e} for s, e in self.busy + mine]
        return Req(lambda: {"calendars": {"primary": {"busy": busy}}})

    def inserts(self):
        return [c[1] for c in self.calls if c[0] == "events.insert"]


class FakeGmail:
    def __init__(self, messages=None):
        self.messages_store, self.drafts_store, self.calls = dict(messages or {}), {}, []

    def users(self):
        return self

    def getProfile(self, userId):
        return Req(lambda: {"emailAddress": "student@example.com"})

    def messages(self):
        return SimpleNamespace(list=self._msg_list, get=self._msg_get)

    def drafts(self):
        return SimpleNamespace(list=self._d_list, get=self._d_get, create=self._d_create)

    def _msg_list(self, userId, q, maxResults):
        self.calls.append(("messages.list", maxResults))
        return Req(lambda: {"messages": [{"id": i} for i in list(self.messages_store)[:maxResults]]})

    def _msg_get(self, userId, id, format, metadataHeaders=None):
        return Req(lambda: self.messages_store[id])

    def _d_list(self, userId, q, maxResults):
        return Req(lambda: {"drafts": [{"id": d} for d in self.drafts_store]})

    def _d_get(self, userId, id, format):
        return Req(lambda: {"id": id, "message": {"raw": self.drafts_store[id]}})

    def _d_create(self, userId, body):
        self.calls.append(("drafts.create", body))

        def run():
            did = f"d{len(self.drafts_store) + 1}"
            self.drafts_store[did] = body["message"]["raw"]
            return {"id": did}
        return Req(run)

    def created(self):
        return [c for c in self.calls if c[0] == "drafts.create"]


def b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode().rstrip("=")


class FakeCtx:
    """MCP context: elicitation supported or not; answers consumed in order."""

    def __init__(self, supports=True, answers=(("accept", True),)):
        caps = SimpleNamespace(elicitation=object() if supports else None)
        self.request_context = SimpleNamespace(
            session=SimpleNamespace(client_params=SimpleNamespace(
                capabilities=caps, clientInfo=SimpleNamespace(name="fake-client", version="1.0"))))
        self.answers, self.prompts = list(answers), []

    async def elicit(self, message, schema):
        self.prompts.append(message)
        action, ok = self.answers.pop(0) if self.answers else ("accept", True)
        if action == "raise":
            raise RuntimeError("client failed")
        return SimpleNamespace(action=action, data=schema(approve=ok) if action == "accept" else None)
