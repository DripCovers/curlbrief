import subprocess
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def run(data, *args, code=0):
    result = subprocess.run([sys.executable, str(ROOT/'curlbrief'), *args],
                            input=data, capture_output=True)
    assert result.returncode == code, result.stderr
    return result.stdout.decode()

class Tests(unittest.TestCase):
    def test_domain(self):
        out=run((ROOT/'examples/domain.json').read_bytes())
        for field in ('Example Registrar','Signed','Expires','ns2.example.com'):
            self.assertIn(field,out)

    def test_missing_fields(self):
        out=run(b'{"objectClassName":"domain","ldhName":"example.org","entities":null}')
        self.assertNotIn('Registrar',out)

    def test_http(self):
        out=run(b'HTTP/2 404\r\nSet-Cookie: private\r\n\r\n{"error":"missing"}')
        self.assertIn('404',out)
        self.assertIn('missing',out)
        self.assertNotIn('private',out)

    def test_head(self):
        self.assertIn('204',run(b'HTTP/1.1 204 No Content\r\n\r\n'))

    def test_json(self):
        out=run(b'{"data":[{"name":"A","apiKey":"hidden"}]}')
        self.assertIn('data[0].name',out)
        self.assertNotIn('hidden',out)

    def test_html(self):
        out=run(b'<html><title>Welcome</title><script>internal</script></html>')
        self.assertIn('Welcome',out)
        self.assertNotIn('internal',out)

    def test_control(self):
        self.assertNotIn('\x1b',run(b'\x1b[31mhello'))

    def test_binary(self):
        self.assertIn('BINARY',run(b'\0\xff'))

    def test_bad_json(self):
        self.assertIn('UNPARSED',run(b'{"bad"'))

    def test_empty(self):
        run(b'',code=1)

    def test_size(self):
        run(bytes(8388609),code=2)

    def test_limit(self):
        self.assertNotIn('second',run(b'{"first":1,"second":2}','-n','1'))

    def test_status_and_structure(self):
        result=run(b'HTTP/2 403\r\nContent-Type: text/html\r\n\r\n<html><h1>Denied</h1><h2>Help</h2><script></script><form></form></html>')
        for expected in ('403 Forbidden','text/html','2 headings','Help','1 script','1 form'):
            self.assertIn(expected,result)

    def test_status_missing(self):
        self.assertIn('Unavailable',run(b'{"status":200}'))

    def test_json_shape(self):
        data=run(b'HTTP/3 200\r\n\r\n{"name":"Hello","count":1}')
        self.assertIn('200 OK',data)
        self.assertIn('2 keys',data)

    def test_redirect(self):
        data=run(b'HTTP/1.1 301 Moved Permanently\r\n\r\nHTTP/2 200\r\n\r\nhello')
        self.assertIn('301 Moved Permanently',data)
        self.assertIn('200 OK',data)
