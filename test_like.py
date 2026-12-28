import importlib.util
import pathlib
import unittest


MODULE_PATH = pathlib.Path(__file__).parents[1] / "skills" / "ig-like" / "like.py"


def load_module():
    spec = importlib.util.spec_from_file_location("ig_like", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BuildRequestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.like = load_module()

    def test_rejects_missing_target(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.like.build_request("like", "1784")

    def test_rejects_two_targets(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.like.build_request("like", "1784", media_id="11", comment_id="22")

    def test_rejects_unknown_action(self):
        with self.assertRaisesRegex(ValueError, "like or unlike"):
            self.like.build_request("share", "1784", media_id="11")

    def test_builds_like_media_request_without_token(self):
        method, url, form = self.like.build_request("like", "1784", media_id="11")
        self.assertEqual(method, "POST")
        self.assertEqual(url, "https://graph.instagram.com/v25.0/1784/likes")
        self.assertEqual(form, {"media_id": "11"})
        self.assertNotIn("token", repr((method, url, form)).lower())

    def test_builds_unlike_comment_request_without_token(self):
        method, url, form = self.like.build_request("unlike", "1784", comment_id="22")
        self.assertEqual(method, "DELETE")
        self.assertEqual(url, "https://graph.instagram.com/v25.0/1784/likes")
        self.assertEqual(form, {"comment_id": "22"})
        self.assertNotIn("token", repr((method, url, form)).lower())


class RunActionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.like = load_module()

    def test_dry_run_never_calls_transport_or_leaks_token(self):
        calls = []
        messages = []
        result = self.like.run_action(
            "like",
            "1784",
            media_id="11",
            execute=False,
            transport=lambda *args: calls.append(args),
            environ={"INSTAGRAM_ACCESS_TOKEN": "super-secret"},
            output_fn=messages.append,
        )
        self.assertEqual(result, 0)
        self.assertEqual(calls, [])
        self.assertNotIn("super-secret", "\n".join(messages))

    def test_rejected_confirmation_never_calls_transport(self):
        calls = []
        result = self.like.run_action(
            "like",
            "1784",
            media_id="11",
            execute=True,
            input_fn=lambda _: "NO",
            transport=lambda *args: calls.append(args),
            environ={"INSTAGRAM_ACCESS_TOKEN": "secret"},
            output_fn=lambda _: None,
        )
        self.assertEqual(result, 2)
        self.assertEqual(calls, [])

    def test_confirmed_like_calls_transport_once(self):
        calls = []
        result = self.like.run_action(
            "like",
            "1784",
            media_id="11",
            execute=True,
            input_fn=lambda _: "LIKE",
            transport=lambda *args: calls.append(args) or {"success": True},
            environ={"INSTAGRAM_ACCESS_TOKEN": "secret"},
            output_fn=lambda _: None,
        )
        self.assertEqual(result, 0)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0:3], ("POST", "https://graph.instagram.com/v25.0/1784/likes", {"media_id": "11"}))
        self.assertEqual(calls[0][3], "secret")

    def test_yes_flag_allows_unlike_without_prompt(self):
        calls = []
        result = self.like.run_action(
            "unlike",
            "1784",
            comment_id="22",
            execute=True,
            assume_yes=True,
            input_fn=lambda _: self.fail("prompt should not be called"),
            transport=lambda *args: calls.append(args) or {"success": True},
            environ={"INSTAGRAM_ACCESS_TOKEN": "secret"},
            output_fn=lambda _: None,
        )
        self.assertEqual(result, 0)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "DELETE")


if __name__ == "__main__":
    unittest.main()
