"""Who CatLog's requests say they come from: the client name catlog-v2/1.0 and, only when the owner sets one, a contact
address. Code holds no address (2026-12-09: a privacy guard refuses to run a script that puts one beside a client name).

The owner may set CATLOG_CONTACT=<e-mail address> in this folder's .env (git-ignored, beside the API keys) or in the
environment. It then goes in the User-Agent, as NCBI E-utilities' email and as OpenAlex's and Crossref's mailto, which
put such requests in their polite pools. Without it every request still works, in the services' public pools."""
import os, urllib.parse
from pathlib import Path

ENV = Path(__file__).resolve().parent.parent / '.env'


def _setting(name):
    value = os.environ.get(name, '').strip()
    if not value and ENV.exists():
        for line in ENV.read_text().splitlines():
            if line.strip().startswith(name + '='):
                value = line.split('=', 1)[1].strip().strip('"\'')
    return value


CONTACT = _setting('CATLOG_CONTACT')
UA = {'User-Agent': f'catlog-v2/1.0 ({CONTACT})' if CONTACT else 'catlog-v2/1.0'}


def param(name='email', sep='&'):
    """'&email=<contact>' for a query string ('mailto' for OpenAlex and Crossref; sep '?' when it is the first
    parameter), or '' when no contact is set."""
    return f'{sep}{name}={urllib.parse.quote(CONTACT, safe="@")}' if CONTACT else ''
