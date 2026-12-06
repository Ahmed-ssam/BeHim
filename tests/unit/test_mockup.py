"""Pages designed as a picture: the prompt writer (mockup_brief), getting the pictures (imagegen) and the rebuild (mockup).

No test here calls a real image API or spends money: providers are given a fake opener. The browser test at the end
runs only with BEHIM_BROWSER_TESTS=1 (it starts Chrome or Edge and needs Google Fonts).
"""

from __future__ import annotations

import base64
import contextlib
import io
import json
import os
import struct
import tempfile
import unittest
import urllib.error
from pathlib import Path

from tests.helpers import FIXTURES

import imagegen
import mockup
import mockup_brief
from behim_lib import InputError

CONTENT = json.loads((FIXTURES / "pages" / "plinth.json").read_text(encoding="utf-8"))
SHORT = {"headline": "Every *drawing* / in its place", "lead": "Stages, drawings and fees for small studios, in one place."}


# ----------------------------------------------------------------------------- picture headers

def png(w: int, h: int) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", w, h) + b"\x08\x06\x00\x00\x00" + b"\x00" * 64


def webp_vp8x(w: int, h: int) -> bytes:
    return b"RIFF" + struct.pack("<I", 30) + b"WEBP" + b"VP8X" + struct.pack("<I", 10) + b"\x00" * 4 + (w - 1).to_bytes(3, "little") + (h - 1).to_bytes(3, "little")


def webp_vp8l(w: int, h: int) -> bytes:
    bits = (w - 1) | ((h - 1) << 14)
    return b"RIFF" + struct.pack("<I", 30) + b"WEBP" + b"VP8L" + struct.pack("<I", 10) + b"\x2f" + bits.to_bytes(4, "little") + b"\x00" * 8


def jpeg(w: int, h: int) -> bytes:
    app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00" + b"\x00" * 9
    sof = b"\xff\xc0" + struct.pack(">H", 17) + b"\x08" + struct.pack(">HH", h, w) + b"\x03" + b"\x00" * 9
    return b"\xff\xd8" + app0 + sof + b"\x00" * 16


class FakeResponse:
    def __init__(self, body: dict):
        self.body = json.dumps(body).encode()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self, n=-1):
        return self.body if n is None or n < 0 else self.body[:n]


class Recorder:
    """A stand-in for urllib's urlopen: records each request and answers with the next canned body."""

    def __init__(self, *answers):
        self.answers, self.requests = list(answers), []

    def __call__(self, req, timeout=None):
        self.requests.append(req)
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return FakeRaw(a) if isinstance(a, bytes) else FakeResponse(a)


class FakeRaw(FakeResponse):
    def __init__(self, raw: bytes):
        self.body = raw


def never(req, timeout=None):
    raise AssertionError("no request may be sent here")


# ----------------------------------------------------------------------------- imagegen: pictures on disk

class PictureFiles(unittest.TestCase):
    def test_sniff(self):
        self.assertEqual(imagegen.sniff(png(10, 10)), "png")
        self.assertEqual(imagegen.sniff(jpeg(10, 10)), "jpeg")
        self.assertEqual(imagegen.sniff(webp_vp8x(10, 10)), "webp")
        self.assertEqual(imagegen.sniff(b"GIF89a....."), "")

    def test_dimensions_of_each_format(self):
        self.assertEqual(imagegen.dimensions(png(1536, 1024)), (1536, 1024))
        self.assertEqual(imagegen.dimensions(webp_vp8x(1536, 1024)), (1536, 1024))
        self.assertEqual(imagegen.dimensions(webp_vp8l(1024, 1536)), (1024, 1536))
        self.assertEqual(imagegen.dimensions(jpeg(1600, 1067)), (1600, 1067))
        with self.assertRaises(InputError):
            imagegen.dimensions(b"not a picture at all")

    def check(self, files: dict) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            for name, data in files.items():
                (Path(d) / name).write_bytes(data)
            return imagegen.check_folder(Path(d))

    def test_check_folder(self):
        self.assertEqual(self.check({"mockup.png": png(1536, 1024), "clean.webp": webp_vp8x(1536, 1024), "phone.jpg": jpeg(1024, 1536)}), [])
        self.assertTrue(any("no mockup" in p for p in self.check({})))
        self.assertTrue(any("1200 pixels" in p for p in self.check({"mockup.png": png(1024, 683)})))
        self.assertTrue(any("landscape" in p for p in self.check({"mockup.png": png(1536, 1536)})))
        self.assertTrue(any("same shape" in p for p in self.check({"mockup.png": png(1536, 1024), "clean.png": png(1536, 864)})))
        self.assertTrue(any("portrait" in p for p in self.check({"mockup.png": png(1536, 1024), "phone.png": png(1536, 1024)})))
        self.assertTrue(any("damaged" in p for p in self.check({"mockup.png": b"\x89PNG\r\n\x1a\nbroken"})))


# ----------------------------------------------------------------------------- imagegen: providers

class Providers(unittest.TestCase):
    KEY = "sk-test-not-a-real-key-123"

    def test_scrub(self):
        self.assertEqual(imagegen.scrub("bad key sk-1 here sk-1", ["sk-1", ""]), "bad key [key] here [key]")

    def test_http_error_is_scrubbed(self):
        err = urllib.error.HTTPError("https://api.openai.com/x", 401, "Unauthorized", {}, io.BytesIO(f"Incorrect API key: {self.KEY}".encode()))
        self.addCleanup(err.close)
        with self.assertRaises(imagegen.ProviderError) as cm:
            imagegen.http_json("https://api.openai.com/x", {}, {}, [self.KEY], Recorder(err))
        self.assertIn("HTTP 401", str(cm.exception))
        self.assertNotIn(self.KEY, str(cm.exception))
        self.assertIn("[key]", str(cm.exception))

    def test_key_only_from_the_environment(self):
        p = imagegen.OpenAI(environ={})
        with self.assertRaises(imagegen.Refused):
            p.need_key()
        self.assertEqual(imagegen.OpenAI(environ={"OPENAI_API_KEY": self.KEY}).key, self.KEY)
        self.assertEqual(imagegen.Gemini(environ={"GOOGLE_API_KEY": "g-1"}).key, "g-1")
        self.assertEqual(imagegen.OpenAI(environ={"BEHIM_OPENAI_IMAGE_MODEL": "m-x"}).model, "m-x")

    def test_openai_requests(self):
        p = imagegen.OpenAI(environ={})
        url, body = p.request("a prompt", "landscape", None)
        self.assertEqual(url, "https://api.openai.com/v1/images/generations")
        self.assertEqual((body["size"], body["n"], body["quality"]), ("1536x1024", 1, "high"))
        url, body = p.request("edit it", "portrait", (png(4, 4), "png"))
        self.assertEqual(url, "https://api.openai.com/v1/images/edits")
        self.assertEqual(body["size"], "1024x1536")
        self.assertTrue(body["images"][0]["image_url"].startswith("data:image/png;base64,"))

    def test_openai_run_and_cost(self):
        pic = png(1536, 1024)
        rec = Recorder({"data": [{"b64_json": base64.b64encode(pic).decode()}],
                        "usage": {"output_tokens": 1000, "input_tokens_details": {"text_tokens": 100, "image_tokens": 0}}})
        p = imagegen.OpenAI(opener=rec, environ={"OPENAI_API_KEY": self.KEY})
        data, cost = p.run("a prompt", "landscape", None)
        self.assertEqual(data, pic)
        self.assertAlmostEqual(cost["usd_estimate"], 0.0305, places=4)
        req = rec.requests[0]
        self.assertTrue(req.full_url.startswith("https://api.openai.com/"))
        self.assertEqual(req.get_header("Authorization"), "Bearer " + self.KEY)
        self.assertEqual(req.get_header("User-agent"), imagegen.USER_AGENT)

    def test_openai_without_a_picture(self):
        p = imagegen.OpenAI(opener=Recorder({"data": []}), environ={"OPENAI_API_KEY": self.KEY})
        with self.assertRaises(imagegen.ProviderError):
            p.run("a prompt", "landscape", None)

    def test_gemini_request_and_run(self):
        p = imagegen.Gemini(environ={})
        url, body = p.request("edit", "portrait", (png(4, 4), "png"))
        self.assertEqual(url, "https://generativelanguage.googleapis.com/v1beta/interactions")
        self.assertEqual(body["response_format"], {"type": "image", "aspect_ratio": "2:3", "image_size": "2K"})
        self.assertEqual([x["type"] for x in body["input"]], ["text", "image"])
        pic = png(1536, 1024)
        rec = Recorder({"steps": [{"type": "model_output", "content": [{"type": "image", "mime_type": "image/png", "data": base64.b64encode(pic).decode()}]}]})
        p = imagegen.Gemini(opener=rec, environ={"GEMINI_API_KEY": "g-key"})
        data, cost = p.run("a prompt", "landscape", None)
        self.assertEqual(data, pic)
        self.assertEqual(rec.requests[0].get_header("X-goog-api-key"), "g-key")
        self.assertEqual(cost["usd_estimate"], 0.0504)

    def test_images_in_older_shape(self):
        b = base64.b64encode(png(8, 8)).decode()
        ans = {"candidates": [{"content": {"parts": [{"text": "here"}, {"inlineData": {"mimeType": "image/png", "data": b}}]}}]}
        self.assertEqual(imagegen.images_in(ans), [b])
        self.assertEqual(imagegen.images_in({"text": "no picture"}), [])


# ----------------------------------------------------------------------------- imagegen: the free providers

ACCOUNT, TOKEN = "0123456789abcdef0123456789abcdef", "cf-test-token-not-real-456"


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


class FreeProviders(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.cfg = Path(self.dir.name)
        self.env = {"BEHIM_CONFIG_DIR": str(self.cfg)}
        self.connected = {**self.env, "CLOUDFLARE_ACCOUNT_ID": ACCOUNT, "CLOUDFLARE_API_TOKEN": TOKEN}

    def ledger(self, day: str, neurons: float):
        (self.cfg / "cloudflare-usage.json").write_text(json.dumps({"day": day, "neurons": neurons}), encoding="utf-8")

    def test_cloudflare_connection_comes_from_the_environment_or_the_setup_file(self):
        p = imagegen.Cloudflare(opener=never, environ=self.env)
        self.assertFalse(p.ready())
        with self.assertRaises(imagegen.Refused) as cm:
            p.need_key()
        self.assertIn("--setup cloudflare", str(cm.exception))
        (self.cfg / "cloudflare.json").write_text(json.dumps({"account_id": ACCOUNT, "api_token": TOKEN}), encoding="utf-8")
        p = imagegen.Cloudflare(opener=never, environ=self.env)
        self.assertEqual((p.account, p.key), (ACCOUNT, TOKEN))
        p = imagegen.Cloudflare(opener=never, environ={**self.env, "CLOUDFLARE_ACCOUNT_ID": "b" * 32, "CLOUDFLARE_API_TOKEN": "env-token"})
        self.assertEqual((p.account, p.key), ("b" * 32, "env-token"))
        with self.assertRaises(InputError):
            imagegen.Cloudflare("no-such-model", environ=self.env)

    def test_cloudflare_flux2_sends_a_form_and_counts_neurons(self):
        pic = png(1536, 1024)
        rec = Recorder({"result": {"image": b64(pic)}, "success": True, "errors": []})
        p = imagegen.Cloudflare(opener=rec, environ=self.connected)
        p.seed = 7
        data, cost = p.run("a prompt", "landscape", None)
        self.assertEqual(data, pic)
        req = rec.requests[0]
        self.assertEqual(req.full_url, f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT}/ai/run/@cf/black-forest-labs/flux-2-klein-4b")
        self.assertEqual(req.get_header("Authorization"), "Bearer " + TOKEN)
        self.assertTrue(req.get_header("Content-type").startswith("multipart/form-data; boundary="))
        body = req.data.decode()
        for name, value in (("prompt", "a prompt"), ("width", "1536"), ("height", "1024"), ("seed", "7")):
            self.assertIn(f'name="{name}"\r\n\r\n{value}\r\n', body)
        self.assertEqual(cost["neurons_estimate"], 156.3)  # 6 tiles of 512x512 at 26.05
        self.assertEqual(json.loads((self.cfg / "cloudflare-usage.json").read_text())["neurons"], 156.3)
        url, shown = p.request("a prompt", "landscape", None)
        self.assertNotIn(ACCOUNT, url)  # a dry run never shows the account

    def test_cloudflare_phoenix_sends_json_and_takes_jpeg_bytes(self):
        pic = jpeg(1536, 1024)
        rec = Recorder(pic)
        p = imagegen.Cloudflare("phoenix-1.0", opener=rec, environ=self.connected)
        data, cost = p.run("a prompt", "landscape", None)
        self.assertEqual(data, pic)
        sent = json.loads(rec.requests[0].data)
        self.assertEqual((sent["width"], sent["height"], sent["num_steps"]), (1536, 1024, 25))
        self.assertEqual(cost["neurons_estimate"], 3430.0)  # 6 tiles at 530 and 25 steps at 10

    def test_cloudflare_stops_at_behims_daily_limit(self):
        p = imagegen.Cloudflare(opener=never, environ=self.connected)
        self.ledger(p.today(), 8900)
        with self.assertRaises(imagegen.OverBudget):
            p.run("a prompt", "landscape", None)
        self.ledger("2000-01-01", 8900)  # yesterday's count doesn't matter
        self.assertTrue(p.has_room(156.3))

    def test_cloudflare_errors_are_scrubbed_and_refusals_explained(self):
        err = urllib.error.HTTPError("https://api.cloudflare.com/x", 400, "Bad", {}, io.BytesIO(f"bad token {TOKEN} for {ACCOUNT}".encode()))
        self.addCleanup(err.close)
        p = imagegen.Cloudflare(opener=Recorder(err), environ=self.connected)
        with self.assertRaises(imagegen.ProviderError) as cm:
            p.run("a prompt", "landscape", None)
        self.assertNotIn(TOKEN, str(cm.exception))
        self.assertNotIn(ACCOUNT, str(cm.exception))
        p = imagegen.Cloudflare(opener=Recorder({"success": False, "errors": [{"message": "unknown field"}]}), environ=self.connected)
        with self.assertRaises(imagegen.ProviderError) as cm:
            p.run("a prompt", "landscape", None)
        self.assertIn("unknown field", str(cm.exception))
        self.assertFalse((self.cfg / "cloudflare-usage.json").exists())  # failures aren't counted

    def test_status_says_whether_cloudflare_is_connected(self):
        st = imagegen.status(self.env)
        self.assertFalse(st["cloudflare"])
        self.assertEqual(st["page_pictures_left"], 57)  # 9,000 // 156.3
        self.ledger(imagegen.Cloudflare(environ=self.connected).today(), 8950)
        st = imagegen.status(self.connected)
        self.assertTrue(st["cloudflare"])
        self.assertEqual((st["neurons_today"], st["page_pictures_left"]), (8950, 0))
        self.assertNotIn(TOKEN, json.dumps(st))

    def test_free_run_needs_no_yes_charge_makes_only_the_mockup_and_sends_the_short_prompt(self):
        rec, said = Recorder({"success": True, "result": {"image": b64(png(1536, 1024))}}), []
        p = imagegen.Cloudflare(opener=rec, environ=self.connected)
        b = brief()
        with tempfile.TemporaryDirectory() as d:
            done = imagegen.run_brief(b, Path(d), p, set(), False, False, log=said.append)
            self.assertEqual([x.name for x in Path(d).iterdir()], ["mockup.png"])
        self.assertEqual([x["step"] for x in done], ["mockup"])
        self.assertTrue(any("leaves out: clean, phone" in s for s in said))
        self.assertTrue(any("156 free neurons" in s for s in said))
        sent = rec.requests[0].data.decode()
        self.assertIn(b["steps"][0]["short"], sent)
        self.assertNotIn(b["steps"][0]["prompt"], sent)

    def test_cli_status_and_a_run_before_connecting(self):
        saved = {k: os.environ.pop(k) for k in ("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN", "BEHIM_CONFIG_DIR") if k in os.environ}
        os.environ["BEHIM_CONFIG_DIR"] = str(self.cfg)
        try:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / "brief.json"
                p.write_text(json.dumps(brief()), encoding="utf-8")
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(imagegen.main(["--status"]), 0)
                self.assertIn("not connected", out.getvalue())
                with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
                    self.assertEqual(imagegen.main(["--brief", str(p), "--provider", "cloudflare"]), 4)
                self.assertIn("--setup cloudflare", err.getvalue())
        finally:
            os.environ.pop("BEHIM_CONFIG_DIR", None)
            os.environ.update(saved)

    LINK = "https://delivery.example.net/out/pic.jpg?sig=private"

    def test_flux3_is_paid_sends_the_gateway_envelope_and_fetches_the_link_without_the_token(self):
        pic = jpeg(1881, 1254)
        rec = Recorder({"state": "Completed", "result": {"image": self.LINK}}, pic)
        p = imagegen.Cloudflare("flux-3-image-klein", opener=rec, environ=self.connected)
        p.seed = 7
        self.assertTrue(p.paid)
        self.assertIn("AI Gateway credits", p.pricing_note)
        self.assertIn("$0.011 a picture at 1.5k", p.pricing_note)
        self.assertEqual(p.neurons(1536, 1024), 0.0)
        data, cost = p.run("a prompt", "landscape", None)
        self.assertEqual(data, pic)
        run, fetch = rec.requests
        self.assertEqual(run.full_url, f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT}/ai/run")
        self.assertEqual(run.get_header("Authorization"), "Bearer " + TOKEN)
        self.assertEqual(json.loads(run.data), {"model": "black-forest-labs/flux-3-image-klein", "input": {
            "prompt": "a prompt", "aspect_ratio": "3:2", "resolution": "1.5k", "seed": 7}})
        self.assertEqual((fetch.full_url, fetch.get_method()), (self.LINK, "GET"))
        self.assertIsNone(fetch.get_header("Authorization"))  # the token stays with Cloudflare
        self.assertEqual(cost, {"usd_estimate": 0.0111, "resolution": "1.5k"})  # 0.009 + 1.25 more megapixels at 0.001667
        self.assertFalse((self.cfg / "cloudflare-usage.json").exists())  # not counted against the free neurons
        url, shown = imagegen.Cloudflare("flux-3-image-klein", "2k", opener=never, environ=self.connected).request("x", "portrait", None)
        self.assertNotIn(ACCOUNT, url)
        self.assertEqual((shown["input"]["aspect_ratio"], shown["input"]["resolution"]), ("2:3", "2k"))
        with self.assertRaises(InputError):
            imagegen.Cloudflare("flux-3-image-klein", "4k", environ=self.env)

    def test_flux3_answer_shapes_and_failures(self):
        pic = png(1536, 1024)
        for answer in ({"success": True, "result": {"status": "Ready", "result": {"sample": self.LINK}}},
                       {"state": "Completed", "result": {"image": b64(pic)}},
                       {"result": {"image": "data:image/png;base64," + b64(pic)}}):
            rec = Recorder(answer, pic) if self.LINK in json.dumps(answer) else Recorder(answer)
            data, _ = imagegen.Cloudflare("flux-3-image-klein", opener=rec, environ=self.connected).run("x", "landscape", None)
            self.assertEqual(data, pic)
        for answer, extra, said in (({"state": "Failed", "result": {}}, (), "'Failed'"),
                                    ({"state": "Completed", "result": {"image": "http://plain.example/p.png"}}, (), "isn't HTTPS"),
                                    ({"state": "Completed", "result": {"image": self.LINK}}, (b"<html>no</html>",), "did not lead to"),
                                    ({"success": False, "errors": [{"message": "insufficient credits"}]}, (), "insufficient credits")):
            with self.subTest(said=said), self.assertRaises(imagegen.ProviderError) as cm:
                imagegen.Cloudflare("flux-3-image-klein", opener=Recorder(answer, *extra), environ=self.connected).run("x", "landscape", None)
            self.assertIn(said, str(cm.exception))
            self.assertNotIn("sig=private", str(cm.exception))
        err = urllib.error.HTTPError("https://api.cloudflare.com/x", 402, "Payment Required", {}, io.BytesIO(f"no credits on {ACCOUNT}".encode()))
        self.addCleanup(err.close)
        with self.assertRaises(imagegen.HTTPFailure) as cm:
            imagegen.Cloudflare("flux-3-image-klein", opener=Recorder(err), environ=self.connected).run("x", "landscape", None)
        self.assertEqual(cm.exception.code, 402)
        self.assertIn("AI Gateway credits", str(cm.exception))
        self.assertNotIn(ACCOUNT, str(cm.exception))

    def test_flux3_needs_yes_charge_and_status_says_it_is_paid(self):
        p = imagegen.Cloudflare("flux-3-image-klein", opener=never, environ=self.connected)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(imagegen.Refused) as cm:
                imagegen.run_brief(brief(), Path(d), p, set(), False, False, log=lambda _: None)
            self.assertIn("--yes-charge", str(cm.exception))
            self.assertIn("AI Gateway credits", str(cm.exception))
            dry = imagegen.run_brief(brief(), Path(d), p, set(), False, True, log=lambda _: None)
        self.assertEqual([x["step"] for x in dry], ["mockup"])
        self.assertEqual(dry[0]["body"]["model"], "black-forest-labs/flux-3-image-klein")
        st = imagegen.status({**self.connected, "BEHIM_CLOUDFLARE_IMAGE_MODEL": "flux-3-image-klein"})
        self.assertEqual((st["model"], st["paid"], st["usd_per_picture_estimate"], st["page_pictures_left"]),
                         ("flux-3-image-klein", True, 0.0111, 57))
        self.assertFalse(imagegen.status(self.connected)["paid"])

    def test_prompt_for_swaps_long_prompts_and_refuses_what_still_doesnt_fit(self):
        p = imagegen.Cloudflare(opener=never, environ=self.env)
        self.assertEqual(imagegen.prompt_for({"id": "mockup", "prompt": "short enough"}, p), "short enough")
        self.assertEqual(imagegen.prompt_for({"id": "mockup", "prompt": "x" * 3000, "short": "the short one"}, p), "the short one")
        with self.assertRaises(InputError):
            imagegen.prompt_for({"id": "mockup", "prompt": "x" * 3000}, p)
        self.assertEqual(imagegen.prompt_for({"id": "mockup", "prompt": "x" * 3000}, imagegen.OpenAI(environ={})), "x" * 3000)


class SetupCloudflare(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.env = {"BEHIM_CONFIG_DIR": self.dir.name}
        self.said = []

    def setup(self, *answers, interactive=True):
        return imagegen.setup_cloudflare(ask=lambda _: "1", ask_secret=lambda _: TOKEN, opener=Recorder(*answers), environ=self.env,
                                         say=self.said.append, interactive=interactive, open_page=lambda _: None)

    def test_refuses_without_a_terminal(self):
        with self.assertRaises(imagegen.Refused) as cm:
            self.setup(interactive=False)
        self.assertIn("own terminal", str(cm.exception))

    def test_checks_the_token_finds_the_account_tests_and_saves(self):
        path = self.setup({"success": True, "result": {"status": "active"}},
                          {"success": True, "result": [{"id": ACCOUNT, "name": "Studio"}]},
                          {"success": True, "result": {"image": b64(png(256, 256))}})
        self.assertEqual(json.loads(path.read_text()), {"account_id": ACCOUNT, "api_token": TOKEN})
        self.assertEqual(path.parent, Path(self.dir.name))
        self.assertTrue(any("Connected" in s for s in self.said))
        self.assertFalse(any(TOKEN in s for s in self.said))
        self.assertEqual(json.loads((Path(self.dir.name) / "cloudflare-usage.json").read_text())["neurons"], 26.05)

    def test_the_test_picture_is_always_free(self):
        self.env["BEHIM_CLOUDFLARE_IMAGE_MODEL"] = "flux-3-image-klein"
        rec = Recorder({"success": True, "result": {"status": "active"}}, {"success": True, "result": [{"id": ACCOUNT}]},
                       {"success": True, "result": {"image": b64(png(256, 256))}})
        imagegen.setup_cloudflare(ask=lambda _: "1", ask_secret=lambda _: TOKEN, opener=rec, environ=self.env,
                                  say=self.said.append, interactive=True, open_page=lambda _: None)
        self.assertTrue(rec.requests[2].full_url.endswith("/ai/run/@cf/black-forest-labs/flux-2-klein-4b"))

    def test_the_account_id_can_be_pasted_as_the_dashboard_address(self):
        # a Workers AI template token can't list accounts (seen on the first live setup), so setup asks for the ID
        rec = Recorder({"success": True, "result": {"status": "active"}}, {"success": True, "result": []},
                       {"success": True, "result": {"image": b64(png(256, 256))}})
        path = imagegen.setup_cloudflare(ask=lambda _: f"https://dash.cloudflare.com/{ACCOUNT}/home", ask_secret=lambda _: TOKEN,
                                         opener=rec, environ=self.env, say=self.said.append, interactive=True, open_page=lambda _: None)
        self.assertEqual(json.loads(path.read_text())["account_id"], ACCOUNT)

    def test_a_token_without_workers_ai_is_not_saved(self):
        denied = urllib.error.HTTPError("https://api.cloudflare.com/x", 403, "Forbidden", {}, io.BytesIO(b"no"))
        self.addCleanup(denied.close)
        with self.assertRaises(imagegen.ProviderError):
            self.setup({"success": True, "result": {"status": "active"}}, {"success": True, "result": [{"id": ACCOUNT}]}, denied)
        self.assertFalse((Path(self.dir.name) / "cloudflare.json").exists())

    def test_an_inactive_token_stops_at_once(self):
        with self.assertRaises(imagegen.ProviderError):
            self.setup({"success": True, "result": {"status": "disabled"}})
        self.assertFalse((Path(self.dir.name) / "cloudflare.json").exists())


# ----------------------------------------------------------------------------- imagegen: running a brief

class FakeProvider(imagegen.Provider):
    name, env = "fake", ("FAKE_KEY",)

    def default_model(self, env):
        return "fake-1"

    def request(self, prompt, aspect, source):
        return "https://example.invalid/x", {"prompt": prompt, "src": base64.b64encode(source[0]).decode() if source else None}

    def run(self, prompt, aspect, source):
        self.need_key()
        self.seen = getattr(self, "seen", []) + [(aspect, source)]
        return (png(1536, 1024) if aspect == "landscape" else png(1024, 1536)), {"usd_estimate": 0.01}


def brief(**kw) -> dict:
    return mockup_brief.build(CONTENT, style="a quiet ink drawing of a studio at dusk", **{**SHORT, **kw})


class RunBrief(unittest.TestCase):
    def test_paid_run_needs_yes_charge(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(imagegen.Refused) as cm:
                imagegen.run_brief(brief(), Path(d), imagegen.OpenAI(opener=never, environ={"OPENAI_API_KEY": "k"}), set(), False, False)
            self.assertIn("--yes-charge", str(cm.exception))
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_dry_run_sends_nothing_and_hides_pictures(self):
        with tempfile.TemporaryDirectory() as d:
            out = imagegen.run_brief(brief(), Path(d), imagegen.OpenAI(opener=never, environ={}), set(), False, True)
        self.assertEqual([o["step"] for o in out], ["mockup", "clean", "phone"])
        self.assertEqual(out[1]["body"]["images"][0]["image_url"], "data:image/png;base64,<base64 of mockup.png>")
        self.assertNotIn("images", out[0]["body"])

    def test_run_saves_each_step_and_chains_edits(self):
        with tempfile.TemporaryDirectory() as d:
            p = FakeProvider(environ={"FAKE_KEY": "x"})
            (Path(d) / "mockup.webp").write_bytes(webp_vp8x(1536, 1024))  # an old picture: replaced, not kept beside the new one
            done = imagegen.run_brief(brief(), Path(d), p, set(), True, False, log=lambda *_: None)
            self.assertEqual(sorted(x.name for x in Path(d).iterdir()), ["clean.png", "mockup.png", "phone.png"])
            self.assertEqual([x["size"] for x in done], [[1536, 1024], [1536, 1024], [1024, 1536]])
            self.assertIsNone(p.seen[0][1])
            self.assertEqual(p.seen[1][1], (png(1536, 1024), "png"))
            self.assertEqual(imagegen.check_folder(Path(d)), [])

    def test_skip_and_missing_source(self):
        with tempfile.TemporaryDirectory() as d:
            p = FakeProvider(environ={"FAKE_KEY": "x"})
            with self.assertRaises(InputError):
                imagegen.run_brief(brief(), Path(d), p, {"mockup"}, True, False, log=lambda *_: None)

    def test_missing_key_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(imagegen.Refused):
                imagegen.run_brief(brief(), Path(d), FakeProvider(environ={}), set(), True, False, log=lambda *_: None)

    def test_load_brief_rejects_protected_names_and_bad_files(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "brief.json"
            b = brief()
            p.write_text(json.dumps(b), encoding="utf-8")
            self.assertEqual(imagegen.load_brief(p)["brand"], "Plinth")
            b["steps"][0]["prompt"] += " Paint it like Dalí."
            p.write_text(json.dumps(b), encoding="utf-8")
            with self.assertRaises(InputError):
                imagegen.load_brief(p)
            p.write_text(json.dumps({"schema": "something-else"}), encoding="utf-8")
            with self.assertRaises(InputError):
                imagegen.load_brief(p)

    def test_cli_refuses_a_paid_run_without_yes_charge(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "brief.json"
            p.write_text(json.dumps(brief()), encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = imagegen.main(["--brief", str(p), "--provider", "openai"])
            self.assertEqual(code, 4)
            self.assertIn("--yes-charge", err.getvalue())
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(imagegen.main(["--brief", str(p)]), 0)
            self.assertTrue((Path(d) / "PROMPTS.md").is_file())


# ----------------------------------------------------------------------------- mockup_brief

class MockupBrief(unittest.TestCase):
    def test_long_headline_and_lead_are_refused(self):
        with self.assertRaises(InputError):
            mockup_brief.build(CONTENT)  # the fixture's h1 is too long to draw reliably
        with self.assertRaises(InputError):
            mockup_brief.build(CONTENT, headline=SHORT["headline"])  # and so is its lead

    def test_prompts_carry_the_exact_words(self):
        b = brief()
        self.assertEqual([s["id"] for s in b["steps"]], ["mockup", "clean", "phone"])
        self.assertEqual([s["from"] for s in b["steps"]], [None, "mockup", "clean"])
        self.assertEqual(b["steps"][2]["aspect"], "portrait")
        p = b["steps"][0]["prompt"]
        for words in ('"Plinth"', '"Every drawing" / "in its place"', 'The word "drawing" in an accent colour', f'"{SHORT["lead"]}"',
                      '"Start a 30-day trial"', '"Stages", "Register", "Trial" and "Questions"', "1536x1024"):
            self.assertIn(words, p)
        self.assertNotIn("..", p)
        self.assertEqual(b["words"]["headline"], ["Every drawing", "in its place"])
        self.assertEqual(b["words"]["cards"], ["Stages", "Register", "Trial"])
        self.assertIn("no text at all", b["steps"][1]["prompt"])

    def test_rules_and_owner_rules_last(self):
        rules = json.loads(mockup_brief.RULES.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            rules["owner"] = [{"id": "o1", "text": "The owner's rule: never use purple."}]
            path = Path(d) / "rules.json"
            path.write_text(json.dumps(rules), encoding="utf-8")
            step = brief(rules_path=path)["steps"][0]
        p = step["prompt"]
        for r in rules["rules"]:
            self.assertIn(r["text"], p)
        self.assertGreater(p.index("never use purple"), max(p.index(r["text"]) for r in rules["rules"]))
        self.assertTrue(step["short"].endswith("The owner's rule: never use purple."))  # the short prompt keeps the owner's rules

    def test_short_prompt_keeps_the_words_and_fits_the_free_models(self):
        for kw in ({}, {"master": "gustav-klimt"}, {"master": "surrealist-dreamscape"}):
            s = brief(**kw)["steps"][0]["short"]
            self.assertLess(len(s), imagegen.Cloudflare.max_prompt)
            for word in ('"Plinth"', '"Every drawing"', '"in its place"', f'"{SHORT["lead"]}"', '"Stages"'):
                self.assertIn(word, s)
            self.assertNotIn("..", s.replace('."', ""))
            # each headline line is named, never joined by a "/" that free models draw as a real character
            self.assertIn('first line "Every drawing", second line "in its place"', s)
            self.assertNotIn('" / "', s)
            self.assertIn('Only "drawing" is italic', s)
            self.assertIn('a menu of 4 links "Stages"', s)
            self.assertIn('titled from left to right "Stages"', s)

    def test_protected_names_and_long_labels(self):
        with self.assertRaises(InputError):
            mockup_brief.build(CONTENT, style="melting clocks in the style of Dalí", **SHORT)
        with self.assertRaises(InputError):
            mockup_brief.build(CONTENT, style="ink", subject="a Magritte sky", **SHORT)
        with self.assertRaises(InputError):
            mockup_brief.build(CONTENT, style="ink", cards=["A card title far too long to draw"], **SHORT)
        with self.assertRaises(InputError):
            mockup_brief.build(CONTENT, style="ink", layout="three-columns", **SHORT)

    def test_master_and_options(self):
        b = mockup_brief.build(CONTENT, master="gustav-klimt", phone=False, layout="hero-centre", nav_button="", **SHORT)
        self.assertEqual([s["id"] for s in b["steps"]], ["mockup", "clean"])
        p = b["steps"][0]["prompt"]
        self.assertIn("Medium:", p)
        self.assertIn("centred in the upper half", p)
        self.assertNotIn("glass cards", p)
        self.assertIn("then a search icon at the right.", p)

    def test_manual_markdown_and_cli(self):
        with tempfile.TemporaryDirectory() as d:
            cp = Path(d) / "content.json"
            cp.write_text(json.dumps(CONTENT), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = mockup_brief.main(["--content", str(cp), "--style", "ink and wash", "--headline", SHORT["headline"],
                                          "--lead", SHORT["lead"], "--out", str(Path(d) / "in")])
            self.assertEqual(code, 0)
            md = (Path(d) / "in" / "PROMPTS.md").read_text(encoding="utf-8")
            self.assertIn("## 1. `mockup.png`: landscape, a new picture", md)
            self.assertIn("## 3. `phone.png` (optional): portrait", md)
            self.assertEqual(imagegen.load_brief(Path(d) / "in" / "brief.json")["layout"], "hero-cards")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(mockup_brief.main(["--content", str(cp), "--style", "ink", "--out", str(Path(d) / "x")]), 2)


# ----------------------------------------------------------------------------- mockup: the layout and the model

LAYOUT = {
    "schema": "behim.layout/1", "mockup": "mockup.png",
    "nav": {"font": "sans", "logo": {"text": "Studio", "box": [100, 14, 260, 70], "font": "script"},
            "links": [{"text": "Home", "box": [560, 24, 640, 58], "href": "#top", "current": True},
                      {"text": "Gallery", "box": [680, 24, 760, 58], "href": "#gallery"}],
            "right": [{"kind": "icon", "icon": "search", "box": [1280, 25, 1320, 62]},
                      {"kind": "button", "text": "Contact", "box": [1350, 19, 1470, 65], "text_box": [1370, 28, 1450, 57], "href": "#contact"}]},
    "hero": [{"role": "h1", "font": "serif", "lines": [{"text": "The", "box": [160, 150, 300, 226]}, {"text": "Dream", "box": [160, 222, 440, 302], "italic": True}]},
             {"role": "lead", "lines": [{"text": "A short line.", "box": [160, 392, 456, 421]}]},
             {"role": "button", "text": "Enter", "box": [166, 479, 391, 532], "text_box": [186, 488, 340, 524], "href": "#works"}],
    "cards": [{"box": [108, 883, 526, 980], "thumb": [137, 897, 244, 962], "title": {"text": "Works", "box": [262, 906, 378, 952]}, "href": "#works"}],
}


def write_layout(d: str, lay: dict) -> Path:
    (Path(d) / "mockup.png").write_bytes(png(1536, 1024))
    p = Path(d) / "layout.json"
    p.write_text(json.dumps(lay), encoding="utf-8")
    return p


class Layout(unittest.TestCase):
    def test_load_and_lines(self):
        with tempfile.TemporaryDirectory() as d:
            lay = mockup.load_layout(write_layout(d, LAYOUT))
            self.assertTrue(Path(lay["mockup"]).is_absolute())
            self.assertEqual(lay["cards"][0]["href"], "#works")
            lines = mockup.text_lines(lay)
        ids = [ln["id"] for ln in lines]
        self.assertEqual(ids, ["logo", "link0", "link1", "navbtn1", "h0l0", "h0l1", "h1l0", "btn2", "card0"])
        by = {ln["id"]: ln for ln in lines}
        self.assertEqual((by["logo"]["font"], by["logo"]["rule"]), ("script", "diff"))
        self.assertEqual((by["navbtn1"]["rule"], by["navbtn1"]["box"]), ("median", [1370.0, 28.0, 1450.0, 57.0]))
        self.assertTrue(by["h0l1"]["italic"])
        self.assertEqual(by["h1l0"]["font"], "sans")
        self.assertEqual((by["card0"]["font"], by["card0"]["band"]), ("serif", "cards"))
        self.assertEqual(len(mockup.ui_rects(lay)), 9 + 2 + 1 + 1)

    def bad(self, change) -> str:
        lay = json.loads(json.dumps(LAYOUT))
        change(lay)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(InputError) as cm:
                mockup.text_lines(mockup.load_layout(write_layout(d, lay)))
        return str(cm.exception)

    def test_bad_layouts(self):
        self.assertIn("schema", self.bad(lambda l: l.update(schema="x")))
        self.assertIn("not found", self.bad(lambda l: l.update(mockup="missing.png")))
        self.assertIn("role 'h1'", self.bad(lambda l: l.update(hero=l["hero"][1:])))
        self.assertIn("x1 > x0", self.bad(lambda l: l["hero"][0]["lines"][0].update(box=[300, 150, 160, 226])))
        self.assertIn("icon must be", self.bad(lambda l: l["nav"]["right"][0].update(icon="rocket")))
        self.assertIn("kind is", self.bad(lambda l: l["nav"]["right"][0].update(kind="slider")))
        self.assertIn("real words", self.bad(lambda l: l["cards"][0]["title"].update(text="  ")))
        self.assertIn("font must be", self.bad(lambda l: l["hero"][0].update(font="gothic")))
        self.assertIn("erase[0]", self.bad(lambda l: l.update(erase=[[50, 50, 10, 60]])))

    def test_erase_paints_out_what_the_page_does_not_use(self):
        lay = json.loads(json.dumps(LAYOUT))
        lay["erase"] = [[96, 331, 585, 416], {"box": [42, 785, 500, 1000], "shape": True, "radius": 14}]
        with tempfile.TemporaryDirectory() as d:
            got = mockup.load_layout(write_layout(d, lay))
        self.assertEqual(got["erase"], [{"box": [96.0, 331.0, 585.0, 416.0], "shape": False, "radius": 0.0},
                                        {"box": [42.0, 785.0, 500.0, 1000.0], "shape": True, "radius": 14.0}])
        self.assertEqual(len(mockup.ui_rects(got)), 9 + 2 + 1 + 1 + 2)  # kept out of the clean-copy comparison
        self.assertEqual(len(mockup.text_lines(got)), 9)  # and never rebuilt as words

    def test_a_link_or_card_title_without_a_box_is_one_the_picture_left_out(self):
        lay = json.loads(json.dumps(LAYOUT))
        lay["nav"]["links"].append({"text": "Trial", "href": "#trial"})
        del lay["cards"][0]["title"]["box"]
        with tempfile.TemporaryDirectory() as d:
            got = mockup.load_layout(write_layout(d, lay))
        lines = {x["id"]: x for x in mockup.text_lines(got)}
        self.assertEqual((lines["link2"]["box"], lines["link2"]["added"]), (None, True))
        self.assertTrue(lines["card0"]["added"])
        self.assertFalse(lines["link0"]["added"])
        self.assertEqual(len(mockup.ui_rects(got)), 9 - 1 + 2 + 1 + 1)  # nothing of theirs to compare with a clean copy


def line(text, font, t, italic=False, wt=400):
    return {"text": text, "font": font, "italic": italic, "script": font == "script", "rule": "diff", "f": 40.0, "ls": 0.0, "wt": wt,
            "colour": "#f4efe6", "target": t, "x": t[0], "y": t[1], "box": t}


class Model(unittest.TestCase):
    def test_calibrate_step(self):
        ln = {"text": "Hello", "f": 40.0, "ls": 0.0, "x": 100.0, "y": 100.0}
        err = mockup.calibrate_step(ln, [100, 100, 200, 140], [102, 98, 212, 142])
        self.assertEqual(err, 12)
        self.assertAlmostEqual(ln["f"], 44.0)  # height 40 -> 44
        self.assertAlmostEqual(ln["ls"], 0.0)  # the larger size already gives the width
        self.assertEqual((ln["x"], ln["y"]), (102.0, 98.0))
        sc = {"text": "Studio", "f": 40.0, "ls": 0.0, "x": 0.0, "y": 0.0, "script": True}
        mockup.calibrate_step(sc, [0, 0, 100, 40], [0, 0, 110, 50])
        self.assertAlmostEqual(sc["f"], 44.0)  # scripts follow the width
        self.assertEqual(sc["ls"], 0.0)
        self.assertEqual(mockup.calibrate_step(dict(ln), None, [0, 0, 1, 1]), 0.0)

    def test_left_out_menu_links_and_card_titles_are_placed_like_their_siblings(self):
        def ln(lid, text, target=None):
            d = {"id": lid, "text": text, "added": target is None}
            return d if target is None else {**d, "target": target, "colour": "#111111"}
        links = [ln("link0", "Stages", [600, 56, 660, 82]), ln("link1", "Register", [700, 56, 780, 82]), ln("link2", "Trial"),
                 ln("link3", "Questions", [820, 56, 910, 82])]
        cards = [[40, 780, 500, 1000], [540, 780, 1000, 1000], [1040, 780, 1500, 1000]]
        titles = [ln("card0", "Stages"), ln("card1", "Register", [690, 836, 850, 880]), ln("card2", "Trial", [1220, 836, 1320, 880])]
        notes = mockup.place_added(links + titles, 290, 1100, cards)
        t = [x["target"] for x in links]
        self.assertEqual([x["placed"] for x in links], [True] * 4)
        gaps = [round(b[0] - a[2], 2) for a, b in zip(t, t[1:])]
        self.assertEqual(len(set(gaps)), 1)  # spaced evenly, at the picture's own gap
        self.assertAlmostEqual(gaps[0], 40.0)
        self.assertAlmostEqual((t[0][0] + t[-1][2]) / 2, 755.0, places=1)  # round the picture's menu centre
        self.assertEqual((links[2]["like"], links[2]["colour"], t[2][1], t[2][3]), ("link0", "#111111", 56, 82))
        self.assertAlmostEqual(t[2][2] - t[2][0], 230 / 23 * 5)  # width from the shown words' letters
        c0 = titles[0]["target"]
        self.assertAlmostEqual((c0[0] + c0[2]) / 2, 270.0)  # the nearest shown title is centred, so this one is too
        self.assertEqual((c0[1], c0[3], titles[0]["like"]), (836.0, 880.0, "card1"))
        self.assertTrue(any("Trial" in n for n in notes) and any("Stages" in n for n in notes))
        left_set = [ln("card0", "Plans"), ln("card1", "Fees", [560, 836, 640, 880])]
        mockup.place_added(left_set, 0, 1, cards[:2])
        self.assertEqual(left_set[0]["target"][0], 60.0)  # a left-set title keeps its inset
        with self.assertRaises(InputError):
            mockup.place_added([ln("link0", "Stages")], 0, 100, [])
        with self.assertRaises(InputError):
            mockup.place_added([ln("card0", "Stages")], 0, 100, cards[:1])

    def test_the_gap_an_erased_line_leaves_is_closed_from_above(self):
        hero = [{"role": "h1", "lines": [{}, {}]}, {"role": "lead", "lines": [{}]}, {"role": "button"}]
        lines = [{"id": "h0l0", "text": "Every drawing", "target": [96, 227, 747, 318]},
                 {"id": "h0l1", "text": "in its place", "target": [102, 416, 537, 506]},
                 {"id": "h1l0", "text": "Stages, drawings", "target": [101, 543, 663, 571]}]
        notes = mockup.close_gaps(hero, lines, [[96, 331, 585, 416]])
        self.assertEqual(lines[0]["target"], [96, 321.5, 747, 412.5])  # one missing line: half the picture's two-line pitch
        self.assertEqual(lines[1]["target"], [102, 416, 537, 506])  # the lines below stay put
        self.assertEqual(lines[2]["target"], [101, 543, 663, 571])
        self.assertIn("'Every drawing' down 94px", notes[0])
        far = [{"id": "h0l0", "text": "A", "target": [96, 227, 300, 318]}, {"id": "h0l1", "text": "B", "target": [96, 416, 300, 506]}]
        self.assertEqual(mockup.close_gaps(hero[:1], far, [[900, 331, 1200, 416]]), [])  # an erase off to the side is no gap
        self.assertEqual(far[0]["target"], [96, 227, 300, 318])

    def test_a_menu_bar_painted_into_the_picture_is_found(self):
        cream, dark = [240, 235, 220], [20, 18, 15]

        def bar(box):  # a cream bar down to y=130, dark art below
            return cream if (box[1] + box[3]) / 2 < 130 else dark
        self.assertEqual(mockup.top_band(bar, 1536, 1024, 96), 131.0)

        def art(box):  # the menu over the painting: different colours left and right
            return cream if box[0] < 700 else dark
        self.assertEqual(mockup.top_band(art, 1536, 1024, 96), 0.0)
        self.assertEqual(mockup.top_band(lambda b: cream, 1536, 1024, 96), 0.0)  # no edge in the top 30%: no bar
        self.assertEqual(mockup.top_band(bar, 1536, 1024, 0), 0.0)

    def test_spacing_stays_readable_and_the_size_gives_way(self):
        # the picture's word is narrower than the real one: spacing alone would close the gaps between words
        ln = {"text": "Stages, drawings and fees", "f": 30.0, "ls": 0.0, "x": 0.0, "y": 0.0}
        mockup.calibrate_step(ln, [0, 0, 500, 30], [0, 0, 380, 30])
        self.assertTrue(ln["fit_width"])
        self.assertAlmostEqual(ln["ls"], mockup.LS_MIN * ln["f"])
        self.assertLess(ln["f"], 30.0)  # smaller letters instead
        self.assertGreater(ln["f"], 30.0 * 0.6)
        f = ln["f"]  # from then on it is sized by width, at the tightest readable spacing
        mockup.calibrate_step(ln, [0, 0, 400, 26], [0, 0, 380, 30])
        self.assertAlmostEqual(ln["f"], f * 380 / 400)
        self.assertAlmostEqual(ln["ls"], mockup.LS_MIN * ln["f"])
        wide = {"text": "Trial", "f": 30.0, "ls": 0.0, "x": 0.0, "y": 0.0}
        mockup.calibrate_step(wide, [0, 0, 60, 30], [0, 0, 300, 30])
        self.assertAlmostEqual(wide["ls"], mockup.LS_MAX * 30.0)  # never spread out past readable either
        menu = {"text": "Register", "f": 20.0, "ls": -5.0, "x": 0.0, "y": 0.0, "shared": True}
        mockup.readable(menu, 80)
        self.assertEqual((menu["f"], menu["ls"]), (20.0, mockup.LS_MIN * 20.0))  # a shared size stays; only spacing moves

    def test_choose_families(self):
        lines = [{"font": "serif"}, {"font": "serif"}, {"font": "sans"}]
        fits = {"Lora": [{"iou": 0.8}, {"iou": 0.6}, None], "Gelasio": [{"iou": 0.95}, None, None],
                "Fraunces": [{"iou": 0.9}, {"iou": 0.9, "noItalic": True}, None], "Inter": [None, None, {"iou": 0.7}],
                "Not In Any List": [{"iou": 1}, {"iou": 1}, {"iou": 1}]}
        ch = mockup.choose_families(fits, lines)
        self.assertEqual(ch["serif"]["family"], "Lora")
        self.assertEqual(ch["serif"]["score"], 0.7)
        self.assertEqual(ch["sans"]["family"], "Inter")

    def test_legible_moves_a_colour_only_as_far_as_needed(self):
        self.assertEqual(mockup.legible("#f4efe6", [0.02, 0.04, 0.08], 3.0), ("#f4efe6", True))  # already reads: unchanged
        fixed, reads = mockup.legible("#b0502c", [0.03, 0.05, 0.08], 3.0)  # a dark orange over a night sky gets lighter
        self.assertTrue(reads)
        self.assertNotEqual(fixed, "#b0502c")
        L = mockup.lum(mockup._rgb(fixed))
        self.assertGreaterEqual(mockup.contrast(L, 0.05), 3.3)
        self.assertGreater(mockup._rgb(fixed)[0], mockup._rgb(fixed)[2])  # still orange, not white
        dark, reads = mockup.legible("#6a6a6a", [0.5, 0.7, 0.85], 4.5)  # dark grey on a light area goes darker
        self.assertTrue(reads)
        self.assertLess(mockup.lum(mockup._rgb(dark)), mockup.lum(mockup._rgb("#6a6a6a")))
        white, reads = mockup.legible("#ffffff", [0.3, 0.5, 0.9], 4.5)  # white over a bright cloud is never turned dark
        self.assertEqual((white, reads), ("#ffffff", False))

    def test_calibration_passes_never_share_a_colour_and_a_region(self):
        lines = model()["lines"]
        passes = mockup.calibration_passes(lines)
        self.assertEqual(sorted(i for p in passes for i in p), sorted(lines))
        for p in passes:
            items = list(p.values())
            for j, (c1, r1) in enumerate(items):
                for c2, r2 in items[j + 1:]:
                    self.assertFalse(c1 == c2 and mockup._overlap(r1, r2))
        crowd = {f"l{i}": {"target": [100, 100 + 4 * i, 300, 140 + 4 * i]} for i in range(5)}  # five lines on top of each other
        self.assertEqual(len(mockup.calibration_passes(crowd)), 2)

    def test_calibration_model_shows_only_the_lines_measured(self):
        cm = mockup.calibration_model(model(), {"h0l0": mockup.CHANNELS[0], "card0": mockup.CHANNELS[2]})
        self.assertTrue(cm["calibrate"])
        self.assertEqual((cm["lines"]["h0l0"]["colour"], cm["lines"]["card0"]["colour"], cm["lines"]["logo"]["colour"]), ("#ff0000", "#0000ff", "transparent"))
        self.assertEqual(model()["lines"]["h0l0"]["colour"], "#f4efe6")  # the real model is untouched
        with tempfile.TemporaryDirectory() as d:
            mockup.render(cm, Path(d))
            self.assertIn("calibration render", (Path(d) / "style.css").read_text(encoding="utf-8"))
            mockup.render(model(), Path(d))
            self.assertNotIn("calibration render", (Path(d) / "style.css").read_text(encoding="utf-8"))

    def test_font_urls_ask_only_for_styles_the_family_has(self):
        lines = {"a": line("A", "serif", [0, 0, 1, 1], wt=700), "b": line("B", "serif", [0, 0, 1, 1], italic=True), "c": line("C", "sans", [0, 0, 1, 1], wt=600)}
        urls = mockup.font_urls({"serif": "Libre Caslon Text", "sans": "Inter"},
                                {"Libre Caslon Text": {"weights": ["400", "700"], "italic": True}, "Inter": {"weights": ["400"]}}, lines)
        self.assertEqual(urls, ["https://fonts.googleapis.com/css2?family=Inter:wght@400&display=swap",
                                "https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:ital,wght@0,400;0,700;1,400&display=swap"])

    def test_plan_sections_marks_what_is_missing(self):
        with tempfile.TemporaryDirectory() as d:
            lay = mockup.load_layout(write_layout(d, LAYOUT))
        notes = []
        secs, footer, href, label = mockup.plan_sections(lay, None, notes.append)
        self.assertEqual([s["id"] for s in secs], ["gallery", "works", "contact"])
        self.assertTrue(all(s["paras"] == ["[Write this section: no content was given for it.]"] for s in secs))
        self.assertEqual(len(notes), 3)
        self.assertEqual(footer[-1], ("Contact", "#contact"))
        self.assertEqual((href, label), ("#contact", "Contact"))
        secs, _, _, _ = mockup.plan_sections(lay, CONTENT, lambda *_: None)
        ids = [s["id"] for s in secs]
        self.assertEqual(ids[:2], ["stages", "register"])
        self.assertIn("contact", ids)
        self.assertEqual(next(s for s in secs if s["id"] == "contact")["action"], ("Start a 30-day trial", "#contact"))
        self.assertEqual(next(s for s in secs if s["id"] == "faq")["items"][0][0], "Is there a free trial?")


def model() -> dict:
    lines = {"logo": line("Studio", "script", [100, 20, 230, 64]), "link0": line("Home", "sans", [580, 30, 630, 52]),
             "link1": line("Gallery", "sans", [690, 30, 760, 52]), "navbtn1": line("Contact", "sans", [1372, 30, 1448, 54]),
             "h0l0": line("The", "serif", [168, 150, 310, 226]), "h0l1": line("Dream", "serif", [158, 222, 440, 302], italic=True),
             "h1l0": line("A short line.", "sans", [160, 392, 456, 421]), "btn2": line("Enter", "sans", [186, 490, 300, 520]),
             "card0": line("Works", "serif", [262, 906, 378, 952])}
    btn = {"fill": "#efe6d6", "fill_hi": "#f6f0e6", "radius": 26, "arrow": None}
    return {"W": 1536, "H": 1024, "lines": lines, "fonts": {"serif": "Lora", "sans": "Inter", "script": "Allura"},
            "nav": {"logo": "logo", "links": [{"line": "link0", "href": "#top", "current": True, "underline": [583, 61, 635, 64], "ucolour": "#f4efe6"},
                                              {"line": "link1", "href": "#gallery", "current": False, "underline": None, "ucolour": "#f4efe6"}],
                    "right": [{"kind": "icon", "icon": "search", "box": [1287, 25, 1326, 62], "colour": "#ffffff"},
                              {"kind": "button", "box": [1357, 19, 1474, 65], "line": "navbtn1", "href": "#contact", **btn}]},
            "hero": [{"role": "h1", "lines": ["h0l0", "h0l1"]}, {"role": "lead", "lines": ["h1l0"]},
                     {"role": "button", "box": [166, 479, 391, 532], "line": "btn2", "href": "#works", **btn,
                      "arrow": {"box": [346, 498, 367, 515], "colour": "#222222"}}],
            "cards": [{"box": [108, 883, 526, 980], "line": "card0", "href": "#works", "thumb": {"box": [137, 897, 244, 962], "file": "img/thumb-1.webp"},
                       "arrow": None, "radius": 22, "border": "#8a8a8a", "tint": ["#202530", "#101318"]}],
            "hero_img": "img/hero.webp", "img_w": 1536, "img_h": 1024, "phone_img": "img/phone.webp",
            "meta": {"brand": "Studio", "lang": "en", "title": "Studio & friends", "description": "A test page.", "alt": "A painted desert."},
            "sections": [{"id": "gallery", "kicker": "", "heading": "Gallery", "paras": ["[Write this section: no content was given for it.]"]},
                         {"id": "works", "kicker": "Works", "heading": "Works", "paras": ["Intro."], "items": [("One", "First.")], "action": ("Go", "#top")}],
            "footer_links": [("Home", "#top"), ("Gallery", "#gallery"), ("Contact", "#contact")], "contact_href": "#contact", "contact_label": "Contact",
            "has_search": True, "font_urls": ["https://fonts.googleapis.com/css2?family=Lora:wght@400&display=swap"],
            "bg": "#101216", "bg2": "#181b20", "ink": "#f4efe6", "accent": "#d9683c", "focus": "#f4efe6", "scrim": "rgba(0, 0, 0, 0.5)"}


class Render(unittest.TestCase):
    def test_render_writes_a_real_page(self):
        with tempfile.TemporaryDirectory() as d:
            mockup.render(model(), Path(d))
            page = (Path(d) / "index.html").read_text(encoding="utf-8")
            css = (Path(d) / "style.css").read_text(encoding="utf-8")
        self.assertIn('<html lang="en">', page)
        self.assertIn("<title>Studio &amp; friends</title>", page)
        self.assertIn('<h1 class="h1"', page)
        self.assertIn(">Dream</span>", page)
        self.assertIn(";--st:italic", page)
        self.assertIn('href="#top" aria-current="page"', page)
        self.assertIn('id="open-search"', page)
        self.assertIn('role="dialog"', page)
        self.assertIn('<source media="(max-aspect-ratio: 28/25)" srcset="img/phone.webp">', page)
        self.assertIn('alt="A painted desert."', page)
        self.assertIn('class="btn cta" href="#works"', page)
        self.assertIn('class="btn nav-btn" href="#contact"', page)
        self.assertIn('<section class="band" id="gallery"', page)
        self.assertEqual(page.count("<h1"), 1)
        self.assertNotIn("__", css.replace("--", ""))
        self.assertIn('--serif: "Lora", Georgia', css)
        self.assertIn("@container (aspect-ratio < 1.12)", css)


# ----------------------------------------------------------------------------- the browser test (opt-in)

@unittest.skipUnless(os.environ.get("BEHIM_BROWSER_TESTS") == "1", "set BEHIM_BROWSER_TESTS=1 to run the browser tests")
class SyntheticMockup(unittest.TestCase):
    """Draw a mockup with known fonts in the browser, then check that mockup.py finds those fonts and puts every line back
    within a few pixels."""

    def test_round_trip(self):
        from tests.unit.mockup_synth import make_synthetic  # noqa: PLC0415 - only for this opt-in test
        with tempfile.TemporaryDirectory() as d:
            lay_path, truth = make_synthetic(Path(d))
            log = []
            res = mockup.build(lay_path, Path(d) / "site", check=True, log=log.append)
            self.assertEqual(res["fonts"]["serif"]["family"], truth["serif"], log)
            self.assertEqual(res["fonts"]["sans"]["family"], truth["sans"], log)
            self.assertLessEqual(res["worst_px"], 4, res["final_error_px"])
            self.assertTrue(res.get("check_passed"), "\n".join(log[-30:]))


if __name__ == "__main__":
    unittest.main()
