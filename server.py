"""Local-only HTTP entry point. Run: python3 server.py."""
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, os, argparse, getpass
from urllib.parse import unquote
from document_import import import_document, MAX_FILE_BYTES
from guided import GuideManager
from harness import Harness, ProviderError, MODES

ROOT=Path(__file__).parent

def _load_dotenv(path=ROOT / ".env"):
    """Read only the two supported project variables, without executing shell code.
    Environment variables already set take precedence. Never print secret values.
    """
    allowed = {"DEEPSEEK_API_KEY", "DEEPSEEK_MODEL"}
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if key not in allowed:
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if value:
            os.environ.setdefault(key, value)

_load_dotenv()
APP=Harness()
GUIDE=GuideManager(provider=APP.provider)
class Handler(BaseHTTPRequestHandler):
    def send_json(self,obj,status=200):
        b=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(b)))
        self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=="/api/config":
            return self.send_json({"live_ready":bool(getattr(APP.provider,"key",None)),"model":getattr(APP.provider,"model","unknown"),"modes":{k:v["label"] for k,v in MODES.items()}})
        if self.path not in ("/","/index.html"):
            return self.send_json({"error":"Not found"},404)
        body=(ROOT/"static/index.html").read_bytes();self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers();self.wfile.write(body)
    def do_POST(self):
        if self.path not in ("/api/run","/api/reset","/api/import","/api/guide"):return self.send_json({"error":"Not found"},404)
        # Protect localhost from unrelated websites attempting cross-origin form submissions.
        if self.headers.get("Origin") and self.headers["Origin"]!=f"http://{self.headers.get('Host')}":
            return self.send_json({"error":"Cross-origin access disabled"},403)
        if self.headers.get("Transfer-Encoding"):
            return self.send_json({"error":"Unsupported transfer encoding"},400)
        if self.path=="/api/import":
            if self.headers.get_content_type()!="application/octet-stream":
                return self.send_json({"error":"请选择 Word 或 PDF 文件。"},415)
            try:
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=MAX_FILE_BYTES:
                    return self.send_json({"error":"单个文件最大 8 MiB，请缩小文件。"},413)
                filename=unquote(self.headers.get("X-File-Name",""))
                if not filename or len(filename)>400:
                    return self.send_json({"error":"文件名无效。"},400)
                content=self.rfile.read(size)
                if len(content)!=size:raise ValueError("文件上传不完整。")
                return self.send_json(import_document(filename,content))
            except (ValueError,TypeError) as e:
                return self.send_json({"error":str(e)[:300]},400)
            except Exception:
                return self.send_json({"error":"文档无法解析，请尝试另存为 Word 或可复制文字的 PDF。"},400)
        if self.headers.get_content_type()!="application/json":return self.send_json({"error":"JSON required"},415)
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=50000:return self.send_json({"error":"Invalid size"},400)
            obj=json.loads(self.rfile.read(size))
            if not isinstance(obj,dict):raise ValueError("Invalid request")
            if self.path=="/api/guide":
                return self.send_json(GUIDE.handle(obj))
            if self.path=="/api/reset":
                s=obj.get("session")
                if isinstance(s,str):APP.memory.reset(s)
                return self.send_json({"ok":True})
            if obj.get("engine")=="deepseek" and not getattr(APP.provider,"key",None):return self.send_json({"error":"未配置 DeepSeek API Key。先用离线演示，或在本地终端配置。"},400)
            run=APP.run(obj.get("mode"),obj.get("text"),obj.get("engine","demo"),obj.get("session"))
            return self.send_json(asdict(run))
        except (ValueError,TypeError) as e:return self.send_json({"error":str(e)[:300]},400)
        except ProviderError as e:
            return self.send_json({"error":str(e),"trace":e.trace,"usage":e.usage,
                                   "session":e.session,"provider":obj.get("engine","demo")},502)
        except Exception:return self.send_json({"error":"本地处理异常。请重新启动或缩短材料。"},500)
    def log_message(self,*args):pass # Avoid logging learner content.
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--deepseek",action="store_true",help="Prompt privately for a DeepSeek API key if not already configured.")
    args=parser.parse_args()
    if args.deepseek and not APP.provider.key:
        APP.provider.key=getpass.getpass("DeepSeek API Key (input hidden): ").strip()
    server=ThreadingHTTPServer(("127.0.0.1",args.port),Handler)
    print(f"StudyBridge: http://127.0.0.1:{args.port} · {'DeepSeek mode available' if APP.provider.key else 'Demo only (no API key)'}",flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
