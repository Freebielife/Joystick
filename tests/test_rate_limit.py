import io
import unittest
from email.message import Message
from urllib.error import HTTPError
from unittest.mock import patch
import assets

class RetryTests(unittest.TestCase):
    def test_429_respects_retry_after(self):
        headers=Message()
        headers["Retry-After"]="15"
        error=HTTPError("https://tonapi.io/v2/test",429,"limit",headers,None)
        response=io.BytesIO(b'{"ok":true}')
        with patch.object(assets,"_next_request",{}), patch.object(assets.time,"sleep") as sleep, patch.object(assets,"urlopen",side_effect=[error,response]):
            self.assertEqual(assets.fetch("/test"),{"ok":True})
            self.assertTrue(any(c.args[0]>=14.9 for c in sleep.call_args_list))

    def test_long_retry_after_does_not_send_another_request(self):
        headers=Message()
        headers["Retry-After"]="900"
        error=HTTPError("https://tonapi.io/v2/test",429,"limit",headers,None)
        with patch.object(assets,"_next_request",{}), patch.object(assets.time,"sleep"), patch.object(assets,"urlopen",side_effect=error) as request:
            with self.assertRaises(HTTPError):
                assets.fetch("/test")
            self.assertEqual(request.call_count,1)

if __name__=="__main__":
    unittest.main()
