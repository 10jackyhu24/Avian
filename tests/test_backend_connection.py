import os
import unittest
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class BackendConnectionTests(unittest.TestCase):
    def test_backend_is_reachable(self):
        #讀backend url 
        url = os.environ.get("BACKEND_HEALTH_URL")
        
        #驗證url是否不為空("" or None)
        self.assertTrue(
            url,
            "Set BACKEND_HEALTH_URL to the backend's " \
            "health-check URL before running this test.",
        )

        #建立請求
        request = Request(url, headers={"Accept": "application/json"})
        try:
                 #發送請求 
            with urlopen(request, timeout=15) as response:
                # http 回應 2xx 為成功(200 <= response < 300)
                self.assertGreaterEqual(response.status, 200)
                self.assertLess(response.status, 300)
        #例外處理1
        except HTTPError as error:
            self.fail(f"Backend returned HTTP {error.code}: {url}")
        #例外處理2
        except URLError as error:
            self.fail(f"Could not connect to backend at {url}: {error.reason}")
        #例外處理3
        except TimeoutError:
            self.fail(f"Timed out connecting to backend at {url}")


if __name__ == "__main__":
    unittest.main()
