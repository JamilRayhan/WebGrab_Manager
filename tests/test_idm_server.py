import unittest
import requests

class TestIDMServer(unittest.TestCase):
    def test_server_running(self):
        response = requests.get("http://127.0.0.1:8080")
        self.assertIn(response.status_code, [200, 404])

    def test_download_endpoint(self):
        url = "https://httpbin.org/image/png"
        data = {"url": url, "filename": "test.png"}
        response = requests.post("http://127.0.0.1:8080/download", json=data)
        self.assertEqual(response.status_code, 200)

if __name__ == "__main__":
    unittest.main()
