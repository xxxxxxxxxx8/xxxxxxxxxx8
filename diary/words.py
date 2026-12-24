"""Turns a database entry about a vulnerability into one line that people can read."""
from __future__ import annotations

import re

LONGEST = 240
WEAKNESSES = {
    89: "SQL injection", 943: "NoSQL injection", 90: "LDAP injection", 643: "XPath injection", 1336: "template injection", 917: "expression injection", 78: "command injection", 77: "command injection", 88: "argument injection",
    94: "code injection", 95: "code injection", 96: "code injection", 98: "file inclusion", 434: "upload of dangerous files", 502: "unsafe deserialization", 611: "XML external entities", 91: "XML injection", 918: "server-side request forgery",
    22: "path traversal", 23: "path traversal", 24: "path traversal", 25: "path traversal", 35: "path traversal", 36: "path traversal", 29: "path traversal", 59: "link following", 73: "file name under foreign control", 1321: "prototype pollution",
    915: "mass assignment", 639: "access by guessed number", 79: "cross-site scripting", 80: "cross-site scripting", 352: "cross-site request forgery", 444: "request smuggling", 93: "header injection", 113: "header injection", 1236: "formula injection",
    601: "open redirect", 384: "session fixation", 613: "session without end", 121: "stack buffer overflow", 122: "heap buffer overflow", 120: "buffer overflow", 787: "write outside of memory bounds", 125: "read outside of memory bounds",
    416: "use after free", 415: "double free", 843: "type confusion", 190: "integer overflow", 191: "integer underflow", 134: "format string", 476: "null pointer", 824: "uninitialized memory", 908: "uninitialized memory", 129: "unchecked array index",
    131: "wrong buffer size", 1284: "unchecked size", 798: "built-in password", 259: "built-in password", 321: "built-in key", 1392: "default password", 1393: "default password", 1391: "weak password", 521: "weak password rules", 912: "hidden function",
    506: "malicious code", 307: "unlimited password guessing", 640: "weak password recovery", 620: "password change without check", 256: "password in plain text", 312: "secrets in plain text", 311: "missing encryption", 319: "transfer in plain text",
    532: "secrets in a log", 522: "badly protected password", 306: "missing login", 288: "way around the login", 305: "way around the login", 290: "faked identity", 294: "replayed login", 302: "way around the login", 303: "wrong login check", 287: "broken login",
    862: "missing permission check", 863: "wrong permission check", 285: "broken permission check", 425: "unprotected page", 266: "wrong privileges", 269: "wrong privileges", 250: "too many privileges", 276: "wrong file permissions", 732: "wrong file permissions",
    295: "unchecked certificate", 347: "unchecked signature", 345: "unchecked origin of data", 346: "unchecked origin", 494: "download without check", 829: "code from an untrusted place", 330: "predictable random numbers", 338: "predictable random numbers",
    331: "predictable random numbers", 327: "weak cryptography", 326: "weak cryptography", 328: "weak cryptography", 916: "weak cryptography", 367: "race condition", 362: "race condition", 470: "unsafe reflection", 565: "trusted cookie", 1188: "unsafe default",
    749: "exposed dangerous function", 552: "files open to everyone", 184: "incomplete block list", 116: "unescaped output", 400: "resource exhaustion", 770: "resource exhaustion", 119: "memory error", 74: "injection", 284: "broken access control",
    668: "broken access control", 693: "missing protection", 20: "unchecked input", 200: "information leak",
}
SPELLED = {word.lower(): word for word in (
    "GitLab GitHub WordPress PHP iOS iPadOS macOS watchOS tvOS visionOS IBM SAP VMware API QNAP QTS UI OS SQL CRM CMS ERP VPN SSL SSH HTTP HTTPS JSON XML AWS NAS IP TP-Link D-Link JetBrains TeamCity FortiOS FortiProxy FortiWeb FortiManager OpenSSL OpenSSH MySQL "
    "MariaDB PostgreSQL SQLite JavaScript Node.js jQuery PHPGurukul TOTOLINK NETGEAR ZTE HPE HP NVIDIA AMD ASUS LG ESXi vCenter MOVEit LibreOffice FreeBSD NetBSD OpenBSD IoT LDAP DNS FTP PDF AI ML LLM vLLM SDK IDE PLC HMI SCADA SSO SAML OAuth JWT RDP VNC SMB NTP "
    "SNMP TCP UDP URL URI HTML CSS CSV XWiki ownCloud Nextcloud NocoDB PowerDNS OpenWrt DrayTek MikroTik WooCommerce LearnPress phpMyAdmin MISP pfSense OPNsense ThinkPHP WSO2 GeoServer ActiveMQ RocketMQ InLong OFBiz HDF5 WebKitGTK QEMU KVM UEFI BIOS SMM GPU CPU "
    "wolfSSL ImageMagick MantisBT MediaWiki HarmonyOS EMUI WebSphere GStreamer FreeRDP ArubaOS DataEase LangChain phpMyFAQ CyberPanel ForgeRock OpenClaw openDCIM EcoStruxure GLPI n8n FreshTomato MarsCTF IT WP PrestaShop OpenHarmony MLflow "
    "ManageEngine ServiceNow SolarWinds BeyondTrust ConnectWise ScreenConnect SonicWall SonicOS PaperCut CrushFTP FileCatalyst ColdFusion SharePoint PowerShell .NET GoAnywhere MFT NetScaler ADC EPMM CVE of and for the in to with by as or on").split()}
MAKERS = {"dlink": "D-Link", "tendacn": "Tenda", "arubanetworks": "Aruba", "deltaww": "Delta Electronics", "schneider-electric": "Schneider Electric", "code-projects": "Code-Projects", "trendmicro": "Trend Micro", "paloaltonetworks": "Palo Alto Networks", "zohocorp": "Zoho",
          "webkitgtk": "WebKitGTK", "sourcefabric": "Sourcefabric", "rockwellautomation": "Rockwell Automation", "westerndigital": "Western Digital", "hikvision": "Hikvision", "lfprojects": "Linux Foundation", "microfocus": "Micro Focus", "flowiseai": "FlowiseAI"}
ACRONYMS = {"sql": "SQL", "xml": "XML", "os": "OS", "ldap": "LDAP", "html": "HTML", "php": "PHP", "csv": "CSV", "json": "JSON"}
NOISE = re.compile(
    r"^(it (has been|was|is) (rated|classified|declared) as|this vulnerability (was|has been) (named|declared)|the (associated )?identifier (of|vdb)|(this|the) (product|patch|name of the patch|identifier|vendor|best)\b|the exploit\b|exploit(ation)? is known|"
    r"(the|an) attack (may|can|might|needs|is possible|could)|it is (possible|recommended|advisable|suggested)|upgrading (to|the)|applying (a|the) patch|remote exploitation|continu(ous|ing) delivery|note:|users are (recommended|advised)|there are no known|a high|"
    r"(affected|this affects|this issue affects|this vulnerability affects|the affected element|impacted is|the impacted element|this impacts)\b)", re.I)
ABOUT = re.compile(r"^[^.]{2,90}? (is|are) (an?|the) [^.]*?(software|platform|framework|library|system|tool|toolkit|application|app|server|plugin|engine|solution|manager|client|package|project|tracker|suite|interface|assistant|gateway|database|dashboard|service|editor|language|program|firewall|router|proxy|cms|module|sdk|runtime|environment|kit|agent|extension|implementation|parser|browser|builder|generator|distribution|store|hub|wiki|panel|provider|product|integration|website|wrapper|repository)\b", re.I)
FOUND_IN = re.compile(r"^(a |an )?([\w\s,-]*?)?(vulnerability|flaw|security flaw|weakness|security vulnerability|issue)( classified as (very )?critical)?(, which was classified as (very )?critical,?)? (was|has been) (found|identified|detected|discovered|determined|reported) in ", re.I)
HANDLED = re.compile(r"\b(?:the manipulation|such manipulation|this manipulation|performing a manipulation|executing a manipulation|executing manipulation|performing manipulation)(?: of the argument (?P<name>.+?))?(?: (?:with|as part of) .+?)? (?:leads to|results in|causes|can lead to|can cause|may lead to) (?P<what>[^.]+)\.", re.I)
IN_FILE = re.compile(r"\bof the file (?P<file>[^\s,;]+?)[.,;]?(?=\s|$)")


AFFECTED = re.compile(r"\b(?:This issue affects|affecting) [^:]{2,140}: (?:from \S+ )?(?P<how>through|before) (?:<=? ?)?(?P<last>[\w.+-]*\d[\w+-]*(?:\.[\w+-]+)*)")
NAMES_THE_WEAKNESS = re.compile(r"^(improper|missing|incorrect|unrestricted|deserialization|authentication|authorization|exposure|use of|server-side|cross-site|insertion|path traversal|external|unauthenticated|sql injection|broken|insecure)\b[^.]*? (vulnerability )?in ", re.I)


def weakness(numbers: list[str]) -> str | None:
    known = [int(number.removeprefix("CWE-")) for number in numbers]
    return next((words for number, words in WEAKNESSES.items() if number in known), None)


def _word(word: str) -> str:
    model = re.search(r"\d", word) and len(re.findall(r"[a-z]", word)) < 6 and not re.match(r"v?\d+(\.\d+)+$", word)
    return SPELLED.get(word.lower()) or MAKERS.get(word) or (word.upper() if model else word[:1].upper() + word[1:])


def _name(text: str) -> str:
    words = re.sub(r"\\(.)", r"\1", text.replace("_", " ")).replace("\\", "").split()
    name = " ".join(map(_word, words))
    return name[:1].upper() + name[1:] if name.split(" ")[0] in {"of", "and", "for", "the", "in", "to", "with", "by", "as", "or", "on"} else name


def product(cpe: list[str] | None) -> str | None:
    """microsoft, 365_apps becomes Microsoft 365 Apps."""
    if not cpe:
        return None
    maker, thing = (part.removesuffix("_project").removesuffix("-project").removesuffix("_firmware") for part in cpe)
    same = re.sub(r"[\W_]", "", thing).lower().startswith(re.sub(r"[\W_]", "", maker).lower())
    return _name(thing if same or cpe[0].endswith("_project") else f"{maker} {thing}")[:70].strip()


def mentioned(text: str) -> str | None:
    """The product in "A flaw was found in Tenda AC8 16.03. This affects ...", for entries that name none."""
    if found := FOUND_IN.match(text):
        rest = text[found.end():]
    elif plugin := re.match(r"^(?:The )?(.{3,70}?) (?:plugin|theme) for WordPress\b", text):
        return f"{plugin[1]} for WordPress"
    else:
        return None
    words = []
    for word in rest.split():
        if words and (re.match(r"v?\d+(\.\d+)+", word) or word.lower() in {"up", "before", "prior", "through", "and", "on", "for", "via", "in", "version", "versions"}):
            break
        words.append(word.rstrip(".,;"))
        if word.endswith((".", ",", ";")):
            break
    return " ".join(words)[:70] or None


def _sentences(text: str) -> list[str]:
    return [part for part in re.split(r"(?<=[a-z0-9)\"'\]][.!?])\s+(?=[A-Z(\"'*])", text) if part]


def versions(text: str) -> str | None:
    affected = AFFECTED.search(text)
    return f"versions {'before' if affected['how'] == 'before' else 'up to'} {affected['last']}" if affected else None


def short(text: str, name: str | None = None, kind: str | None = None) -> str:
    """The point of a description, without the phrases that every entry repeats."""
    text = re.sub(r"\*\*\s*(DISPUTED|UNSUPPORTED WHEN ASSIGNED)\s*\*\*\s*", "", " ".join(text.split()))
    text = re.sub(r"(?<=[a-z\d)])\.(?=(This|The|An?|It|In) )", ". ", text)
    text = re.sub(r"https?://(www\.)?([^\s/]+)\S*", r"\2", text)
    since = versions(text)
    if handled := HANDLED.search(text):
        file, name_of = IN_FILE.search(text), handled["name"]
        place = f"{file['file']}" if file else None
        subject = f"The argument {name_of}" + (f" of {place}" if place else "") if name_of else place or "A crafted request"
        result = re.sub(r"\b[a-z]+\b", lambda found: ACRONYMS.get(found[0], found[0]), handled["what"].strip())
        text = f"{subject} leads to {result}."
    elif (fixed := re.match(r"^.{0,220}?vulnerability in (?P<where>.+?)(?: that| which|, which)? allows (?P<what>.+?)\.(?=\s|$)", text)) and (name or " contain" not in text[:fixed.start("where")]):
        what = fixed["what"].rstrip(".")
        if since and name and kind and what.lower() == kind.lower():
            text = f"{since[0].upper()}{since[1:]}."
        else:
            text = f"{fixed['where'][0].upper()}{fixed['where'][1:]} allows {what}" + (f", {since}" if since else "") + "."
    else:
        kept = [part for part in _sentences(text) if not NOISE.match(part)]
        while name and len(kept) > 1 and (FOUND_IN.match(kept[0]) or ABOUT.match(kept[0])):
            kept = kept[1:]
        if since and name and kind and len(kept) == 1 and NAMES_THE_WEAKNESS.match(kept[0]):
            kept = [f"{since[0].upper()}{since[1:]}."]
        text = " ".join(kept or _sentences(text))
    text = text.strip()
    if len(text) > LONGEST:
        whole = ""
        for part in _sentences(text):
            if len(whole) + len(part) > LONGEST:
                break
            whole = f"{whole} {part}".strip()
        text = whole if len(whole) > 60 else re.sub(r"[\s,;:(-]+\S*$", "", text[:LONGEST]) + "…"
    return text if text.endswith((".", "…", "!", "?")) else f"{text}."


def plain(text: str) -> str:
    """Safe inside Markdown: nothing in a description may become a link, a tag or formatting."""
    return re.sub(r"([\\`*_\[\]<>|~])", r"\\\1", text)


def line(bug: dict) -> str:
    name, kind = product(bug["cpe"]) or mentioned(bug["text"]), weakness(bug["cwe"])
    what = ", ".join(part for part in (name, kind) if part)
    text = f"{bug['title'].removesuffix(' Vulnerability')}." if bug.get("title") else short(bug["text"], name, kind)
    score = f"{bug['score']:.1f}" if bug["score"] else "unrated"
    return f"- **{score}** [{bug['id']}](https://nvd.nist.gov/vuln/detail/{bug['id']}): " + (f"{plain(what)}. " if what else "") + plain(text) + (" *Used in attacks.*" if bug.get("exploited") else "")


def message(bug: dict) -> str:
    name = product(bug["cpe"]) or mentioned(bug["text"])
    return f"Note {bug['id']}" + (f" in {name}" if name else "")

