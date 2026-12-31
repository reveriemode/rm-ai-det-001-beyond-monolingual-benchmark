"""Deterministic Unicode NFC prose-hygiene linter, script checks, and CMI scoring."""

from __future__ import annotations

import itertools
import re
import unicodedata
import urllib.parse
from collections import Counter
from dataclasses import dataclass

# Terminal sentence punctuation across Latin, Devanagari, Bengali, Tamil, Arabic/Urdu, Greek,
# and Cyrillic scripts.
TERMINAL_CHARS = ".?!\u0964\u0965\u06d4\u061f\u037e"
CLOSING_QUOTES = "\"'\u201d\u2019\u00bb)]}"
PARA_TERMINAL_RE = re.compile(
    rf"[{re.escape(TERMINAL_CHARS)}][{re.escape(CLOSING_QUOTES)}]*$"
)
SENT_SPLIT_RE = re.compile(
    rf"(?<=[{re.escape(TERMINAL_CHARS)}])(?:[{re.escape(CLOSING_QUOTES)}]*)\s+"
)
ABBREV_TAIL_RE = re.compile(
    r"\b(?:Dr|Mr|Mrs|Ms|Prof|Sr|Sra|Drs|St|Jr|vs|etc|al|cf|No|Fig|Vol|Ch|Sec|"
    r"e\.g|i\.e|U\.S|U\.K|EE|UU|[A-Z])\.$"
)

# Banned web, markup, code, list, math, lyric, and chat artifacts.
URL_RE = re.compile(
    r"(?:https?://|ftp://|mailto:|www\.[a-z0-9-]+|doi\.org/|10\.\d{4,9}/\S+|"
    r"\b[a-z0-9][a-z0-9-]{1,40}\.(?:com|org|net|edu|gov|io|in|pk|es|mx|uk|info|biz)/\S*)",
    re.IGNORECASE,
)
HTML_RE = re.compile(
    r"(?:</?[a-zA-Z!][^>\n]{0,100}>|&(?:nbsp|amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)"
)
MARKDOWN_RE = re.compile(
    r"(?:^#{1,6}\s+|```|~~~|\*\*[^*\n]{1,120}\*\*|__[^_\n]{1,120}__|"
    r"\[[^\]]{1,90}\]\([^)\n]{1,180}\)|^\s*>\s+|`[^`\n]{1,120}`)",
    re.MULTILINE,
)
CODE_MATH_RE = re.compile(
    r"(?:\\frac\b|\\begin\{|\\end\{|\\sum\b|\\int\b|\$[^$\n]{1,80}\$|"
    r"\b(?:SELECT\s+\*\s+FROM|console\.log\(|function\s*\(|public\s+static\s+void|"
    r"import\s+[a-zA-Z_]|def\s+[a-zA-Z_]\w*\s*\()|"
    r"[{}]|(?:\|\s*[^|\n]+\s*\|))",
)
LIST_LINE_RE = re.compile(
    r"^\s*(?:[-*\u2022\u25aa\u2023]\s+|\d{1,3}[.)]\s+|\([a-zA-Z0-9]{1,3}\)\s+)",
    re.MULTILINE,
)
LYRICS_CHAT_BOILER_RE = re.compile(
    r"(?:\[\s*(?:chorus|verse|bridge|intro|outro|hook|refrain|music|applause|laughter)\s*\]|"
    r"[\u266a\u266b\u266c\u2669]|"
    r"\b(?:chorus|refrain|lyrics|stanza|singer|lyricist)\s*:|"
    r"^(?:user|assistant|system|human|ai|bot|speaker\s*\d+|q|a)\s*:|"
    r"\b(?:cookie\s+policy|privacy\s+policy|all\s+rights\s+reserved|subscribe\s+to\s+our\s+newsletter|"
    r"click\s+here|read\s+more\s*:|share\s+on\s+(?:facebook|twitter|whatsapp)|leave\s+a\s+comment|"
    r"sign\s+up\s+for\s+free|terms\s+of\s+service)\b|"
    r"\b(?:as\s+an\s+ai|language\s+model|word\s+count\s*:)\b|"
    r"^(?:sure|certainly|here\s+is|here's|below\s+is|por\s+supuesto|aqu\u00ed\s+tienes|berikut\s+adalah)\b)",
    re.IGNORECASE | re.MULTILINE,
)
SLASH_VERSE_RE = re.compile(r"(?:\s/\s.*){3,}")
HASHTAG_HANDLE_RE = re.compile(r"(?:^|\s)[@#][A-Za-z0-9_]{3,}")
GLUED_DOT_WORD_RE = re.compile(r"[a-z]{3,}\.[a-z]{2,}", re.IGNORECASE)
ELONGATED_OR_SPAM_PUNCT_RE = re.compile(r"(?:([a-zA-Z])\1{3,}|[?!]{2,}|\.{2,}|<<|>>)")

NSFW_OR_SEO_SPAM_RE = re.compile(
    r"\b(?:term\s+paper|academic\s+writing\s+service|buy\s+essay|essay\s+writing\s+service|"
    r"download\s+mp4|free\s+mp3|casino|betting|payday\s+loan)\b",
    re.IGNORECASE,
)

NON_TARGET_LATIN_STOPWORDS = {
    "yang", "dengan", "untuk", "dalam", "tidak", "dari", "pada", "adalah", "telah", "dapat",
    "sebagai", "oleh", "atau", "mereka", "kita", "kami", "saya", "anda", "tersebut", "kerana",
    "karena", "bahawa", "bahwa", "kepada", "sudah", "bukan", "ang", "mga", "nang", "siya",
    "nila", "upang", "dahil", "kapag", "kung", "katika", "kwenye", "lakini",
    "n\u00e3o", "s\u00e3o", "voc\u00ea", "tamb\u00e9m", "ent\u00e3o", "atrav\u00e9s", "muito",
    "pela", "pelo", "dans", "avec", "sont", "cette", "mais", "nous", "vous", "nicht", "auch",
    "sich", "werden",
}

# ISO-15919 / IAST academic lossless transliteration characters (macrons and retroflex underdots).
ISO15919_CHARS = set(
    "\u0101\u012b\u016b\u1e5b\u1e5d\u1e37\u1e45\u1e6d\u1e0d\u1e47\u015b\u1e63\u1e25\u1e41\u1e43"
    "\u0113\u014d\u0100\u012a\u016a\u1e5a\u1e6c\u1e0c\u1e46\u015a\u1e62\u1e24"
)

TRANSLIT_MIRROR_DOMAINS = (
    "transliterate",
    "hinditracks",
    "lyricsbell",
    "lyricsmint",
    "bollywoodlyrics",
    "filmylyrics",
    "glamsham",
    "smule.com",
    "azlyrics",
    "genius.com",
    "lyricstranslate",
    "chords",
    "shayari",
    "ghazal",
)

EN_CORE_LEXICON = {
    "the", "and", "but", "or", "for", "nor", "yet", "so", "of", "to", "in", "on", "at", "by",
    "with", "from", "into", "onto", "upon", "about", "above", "below", "under", "over", "after",
    "before", "between", "through", "during", "without", "within", "against", "among", "around",
    "across", "behind", "beyond", "toward", "towards", "because", "although", "though", "while",
    "whereas", "unless", "until", "since", "whether", "if", "when", "where", "why", "how",
    "which", "what", "who", "whom", "whose", "that", "this", "these", "those", "my", "your",
    "his", "her", "its", "our", "their", "you", "he", "she", "it", "we", "they", "them", "him",
    "us", "is", "are", "was", "were", "be", "been", "being", "am", "have", "has", "had", "having",
    "do", "does", "did", "doing", "will", "would", "shall", "should", "can", "could", "may",
    "might", "must", "not", "never", "always", "often", "sometimes", "usually", "already", "still",
    "just", "only", "even", "also", "too", "very", "much", "many", "more", "most", "some", "any",
    "every", "each", "other", "another", "such", "own", "same", "new", "old", "good", "high",
    "small", "large", "great", "long", "little", "right", "early", "young", "important",
    "different", "public", "national", "people", "time", "year", "years", "way", "day", "days",
    "thing", "things", "world", "life", "work", "school", "students", "country", "system",
    "government", "number", "water", "money", "story", "fact", "month", "study", "book", "job",
    "business", "issue", "house", "service", "friend", "power", "hour", "game", "city",
    "community", "market", "company", "change", "health", "today", "online", "digital", "modern",
    "future", "support", "process", "level", "growth", "access", "quality", "network", "research",
    "training", "need", "needs", "make", "makes", "made", "take", "takes", "took", "give", "gives",
    "find", "found", "think", "know", "known", "become", "became", "help", "helps", "keep",
    "start", "started", "feel", "feels", "seem", "seems", "leave", "left", "bring", "brought",
    "however", "therefore", "moreover", "furthermore", "meanwhile", "instead", "especially",
    "actually", "really", "simply", "quickly", "easily", "clearly", "directly", "recently",
}

EN_STRICT_FUNCTION = {
    "the", "with", "from", "which", "their", "would", "could", "should", "between", "through",
    "without", "although", "whereas", "however", "therefore", "these", "those", "because",
    "have", "has", "had", "were", "been", "being", "into", "about", "during", "against",
}

HI_UR_ROMAN_LEXICON = {
    "mein", "men", "mai", "main", "ka", "ke", "ki", "ko", "se", "par", "pe", "ne", "tak",
    "liye", "sath", "saath", "bare", "baare", "baad", "bad", "pehle", "pahle", "andar", "bahar",
    "upar", "neeche", "niche", "samne", "saamne", "piche", "peeche", "darmiyan", "khilaf",
    "mutabiq", "tahat", "tehat", "zariye", "dauran", "bina", "baghair", "alawa", "ilawa",
    "wajah", "taraf", "tarah", "jagah", "bajaye", "nisbat", "barabar",
    "hai", "hain", "tha", "the", "thi", "thin", "ho", "hoon", "hun", "hota", "hoti", "hote",
    "hua", "hui", "hue", "huye", "hona", "hone", "hoga", "hogi", "honge", "kar", "karta",
    "karti", "karte", "kiya", "kiye", "kiyi", "karna", "karne", "karke", "karega", "karegi",
    "karenge", "raha", "rahi", "rahe", "gaya", "gayi", "gaye", "gai", "gae", "jata", "jati",
    "jate", "jana", "jane", "aaya", "aayi", "aaye", "ata", "ati", "ate", "ana", "ane", "diya",
    "diye", "dena", "dene", "deta", "deti", "dete", "liya", "lena", "lene", "leta",
    "leti", "lete", "sakta", "sakti", "sakte", "sakna", "chuka", "chuki", "chuke", "chahiye",
    "chahte", "chahta", "chahti", "lagta", "lagti", "lagte", "laga", "lagi", "lage", "milta",
    "milti", "milte", "mila", "mili", "mile", "rakha", "rakhi", "rakhe", "rakhna", "dekha",
    "dekhi", "dekhe", "dekhna", "kaha", "kahte", "kehte", "kehna", "bataya", "banaya", "banayi",
    "banaye", "banta", "banti", "bante", "shuru", "shuroo", "khatam", "istemal", "hasil", "haasil",
    "shamil", "shaamil", "maujood", "mojood", "paida", "waqia",
    "aur", "ya", "wa", "lekin", "magar", "parantu", "kintu", "kyunki", "kyunke", "kyonki",
    "chunke", "chunki", "agar", "jab", "tab", "jahan", "wahan", "yahan", "kahan", "kaise",
    "kaisa", "kaisi", "kitna", "kitni", "kitne", "bhi", "toh", "nahi", "nahin", "mat",
    "yeh", "ye", "woh", "wo", "is", "us", "in", "un", "iska", "iske", "iski", "uska", "uske",
    "uski", "inka", "inke", "inki", "unka", "unke", "unki", "unhon", "inhon", "jin", "jis",
    "jiska", "jiske", "jiski", "jo", "koi", "kisi", "kuch", "kuchh", "sab", "sabhi", "har",
    "apna", "apne", "apni", "khud", "hum", "ham", "hamara", "hamare", "hamari", "tum", "aap",
    "bahut", "bohat", "bohot", "zyada", "ziyada", "kam", "thoda", "thodi", "thode", "bilkul",
    "sirf", "fakat", "aksar", "hamesha", "kabhi", "abhi", "aaj", "kal", "phir", "fir", "dobara",
    "ek", "do", "teen", "char", "panch", "dusra", "dusre", "dusri", "teesra", "pehla",
    "pehli", "akhiri", "naya", "naye", "nayi", "purana", "purane", "purani", "bada", "bade",
    "badi", "chota", "chote", "choti", "acha", "achha", "ache", "achhe", "achi", "achhi",
    "log", "logon", "desh", "mulk", "duniya", "zindagi", "waqt", "samay", "saal", "din",
    "kaam", "baat", "cheez", "paisa", "paise", "sarkar", "hakoomat", "hukumat", "bazaar",
    "shehar", "shahar", "gaon", "ghar", "parivar", "khandan", "bachche", "bachon", "taaleem",
    "shiksha", "sehat", "ilaj", "kitab", "zaban", "bhasha", "tareekh", "taarikh", "itihas",
    "samaj", "muashra", "qanoon", "kanoon", "faisla", "masla", "masail", "zaroorat", "zaruri",
    "zaroori", "eham", "khas", "khaas", "aam", "mukhtalif", "alag", "behtar", "mushkil", "aasan",
}

ES_CORE_LEXICON = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "del", "al", "y", "e", "o", "u",
    "pero", "sino", "aunque", "porque", "cuando", "donde", "mientras", "segun", "hacia", "hasta",
    "desde", "entre", "sobre", "sin", "tras", "durante", "mediante", "para", "por", "con", "que",
    "quien", "quienes", "cuyo", "cuya", "cual", "cuales", "este", "esta", "estos", "estas", "ese",
    "esa", "esos", "esas", "aquel", "aquella", "mi", "mis", "tu", "tus", "su", "sus", "nuestro",
    "nuestra", "nuestros", "nuestras", "yo", "ella", "nosotros", "ellos", "ellas", "me",
    "te", "se", "nos", "le", "les", "lo", "es", "son", "era", "eran", "fue", "fueron", "ser",
    "estar", "estan", "estaba", "estaban", "estuvo", "hay", "habia", "hubo", "tiene",
    "tienen", "tenia", "tener", "hace", "hacen", "hizo", "hacer", "puede", "pueden", "podia",
    "poder", "debe", "deben", "quiere", "quieren", "dice", "dicen", "dijo", "todo", "toda",
    "todos", "todas", "muy", "mas", "menos", "tambien", "tampoco", "siempre", "nunca", "ahora",
    "despues", "antes", "hoy", "ayer", "manana", "aqui", "alli", "asi", "bien", "mal", "mejor",
    "peor", "grande", "grandes", "nuevo", "nueva", "nuevos", "nuevas", "otro", "otra", "otros",
    "otras", "mismo", "misma", "cada", "poco", "mucho", "mucha", "muchos", "muchas", "vida",
    "tiempo", "mundo", "pais", "ciudad", "gente", "familia", "trabajo", "casa", "dia", "dias",
    "ano", "anos", "vez", "veces", "parte", "forma", "manera", "caso", "gobierno", "historia",
    "calle", "barrio", "escuela", "dinero", "comida", "agua", "noche", "tarde", "verdad",
    "problema", "problemas", "cambio", "cambios", "comunidad", "personas", "sistema", "estado",
    "nacional", "desarrollo", "proceso", "nivel", "cuenta", "ademas", "embargo", "entonces",
}

ES_DIACRITICS = set("\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc\u00c1\u00c9\u00cd\u00d3\u00da\u00d1\u00dc")

SLICE_EXPECTED_SCRIPT = {
    "spa_Latn": "LATIN",
    "ind_Latn": "LATIN",
    "swh_Latn": "LATIN",
    "fil_Latn": "LATIN",
    "eng_Latn": "LATIN",
    "fra_Latn": "LATIN",
    "srp_Latn": "LATIN",
    "urd_Latn": "LATIN",
    "hin_Latn": "LATIN",
    "ben_Latn": "LATIN",
    "arb_Latn": "LATIN",
    "Spanglish": "LATIN",
    "Hinglish": "LATIN_OR_DEVA",
    "ben_Beng": "BENGALI",
    "tam_Taml": "TAMIL",
    "tel_Telu": "TELUGU",
    "hin_Deva": "DEVANAGARI",
    "urd_Arab": "ARABIC",
    "arb_Arab": "ARABIC",
    "ell_Grek": "GREEK",
    "srp_Cyrl": "CYRILLIC",
}

ES_EN_COGNATES_NEUTRAL = {
    "hotel", "club", "internet", "radio", "video", "portal", "normal", "general", "natural",
    "cultural", "social", "local", "total", "final", "original", "digital", "global", "legal",
    "real", "ideal", "formal", "personal", "hospital", "animal", "doctor", "director", "actor",
    "factor", "sector", "error", "horror", "favor", "color", "control", "alcohol", "festival",
    "material", "tutorial", "blog", "web", "email", "online", "software", "hardware",
}
ES_EXACT_Y_WORDS = {"y", "hoy", "muy", "soy", "voy", "doy", "estoy", "hay", "rey", "ley"}
EN_SPANGLISH_ORTHO_RE = re.compile(
    r"(?:^(?:st|sp|sc|sk|sl|sm|sn|sw|sh|th|wh|wr|kn)[a-z]{2,}|"
    r"(?:ck|gh|ph|sh|th|wh|[^cz]oo|[^lr]ee)[a-z]*|"
    r"[a-z]{2,}(?:ing|ings|ed|tion|tions|ment|ments|ness|ship|ful|less|able|ible|ight|ould|ough|"
    r"ly|fy|ry|ty|gy|cy|by|ny|py|sy|vy|zy|rk|lk|nk|sk|ft|pt|ct|xt|lp|mp|sp|rp|up|ap|ip|op|ep|"
    r"ch|sh|th|ck|ng|ll|ss|ff|tt)$)"
)
ES_SPANGLISH_ORTHO_RE = re.compile(
    r"[a-z]{2,}(?:cion|sion|dad|tad|mente|miento|aje|anza|encia|ancia|ismo|ista|ero|era|eros|eras|"
    r"ito|ita|itos|itas|ando|iendo|ado|ada|ados|adas|ido|ida|idos|idas|amos|emos|imos|aron|ieron|"
    r"aba|aban|aran|eran|eria|erian|aste|iste|arse|erse|irse|arlo|erlo|irlo)$"
)


@dataclass
class LintResult:
    """Structured output of deterministic document prose-hygiene validation."""

    ok: bool
    reasons: list[str]
    words_ws: int
    chars_total: int
    chars_non_ws: int
    pangram_credits: int
    n_paragraphs: int
    n_sentences: int
    is_nfc: bool
    primary_script_ratio: float
    cmi: float | None = None
    cmi_details: dict | None = None
    romanized_details: dict | None = None


def normalize_nfc(text: str) -> str:
    """Apply deterministic Unicode NFC normalization while preserving paragraph breaks."""
    t = unicodedata.normalize("NFC", text or "")
    t = t.replace("\ufeff", "").replace("\u200b", "")
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"[\u00a0\u202f\u2009\t]", " ", t)
    paras: list[str] = []
    for raw_p in re.split(r"\n\s*\n", t.strip()):
        lines = [re.sub(r" +", " ", ln.strip()) for ln in raw_p.splitlines() if ln.strip()]
        if lines:
            paras.append(" ".join(lines))
    return "\n\n".join(paras)


def words_whitespace(text: str) -> int:
    """Count whitespace-delimited words."""
    return len(text.split())


def chars_non_whitespace(text: str) -> int:
    """Count non-whitespace characters."""
    return len(re.sub(r"\s+", "", text))


def pangram_credits(text: str) -> int:
    """Return Pangram 4.2 credit tier (1 credit per started 100 whitespace words)."""
    w = words_whitespace(text)
    return max(1, (w + 99) // 100) if w > 0 else 0


def split_sentences_multilingual(text: str) -> list[str]:
    """Split multi-paragraph multilingual prose on script-valid terminal punctuation."""
    sents: list[str] = []
    for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
        flat = re.sub(r"\s+", " ", para)
        parts = SENT_SPLIT_RE.split(flat)
        merged: list[str] = []
        for seg in parts:
            seg = seg.strip()
            if not seg:
                continue
            if merged and ABBREV_TAIL_RE.search(merged[-1]):
                merged[-1] = f"{merged[-1]} {seg}"
            else:
                merged.append(seg)
        for s in merged:
            if words_whitespace(s) >= 3 and PARA_TERMINAL_RE.search(s):
                sents.append(s)
    return sents


def _char_script_family(ch: str) -> str:
    cp = ord(ch)
    if (0x0041 <= cp <= 0x024F) or (0x1E00 <= cp <= 0x1EFF):
        return "LATIN"
    if 0x0900 <= cp <= 0x097F:
        return "DEVANAGARI"
    if 0x0980 <= cp <= 0x09FF:
        return "BENGALI"
    if 0x0B80 <= cp <= 0x0BFF:
        return "TAMIL"
    if 0x0C00 <= cp <= 0x0C7F:
        return "TELUGU"
    if (
        (0x0600 <= cp <= 0x06FF)
        or (0x0750 <= cp <= 0x077F)
        or (0xFB50 <= cp <= 0xFDFF)
        or (0xFE70 <= cp <= 0xFEFF)
    ):
        return "ARABIC"
    if (0x0370 <= cp <= 0x03FF) or (0x1F00 <= cp <= 0x1FFF):
        return "GREEK"
    if 0x0400 <= cp <= 0x052F:
        return "CYRILLIC"
    return "OTHER"


def check_script_ratio(text: str, expected: str) -> tuple[float, dict[str, int]]:
    """Measure fraction of alphabetic letters matching the expected script family."""
    counts: Counter[str] = Counter()
    for ch in text:
        if unicodedata.category(ch).startswith("L"):
            counts[_char_script_family(ch)] += 1
    total = sum(counts.values())
    if total == 0:
        return 0.0, {}
    if expected == "LATIN_OR_DEVA":
        ok_cnt = counts["LATIN"] + counts["DEVANAGARI"]
    else:
        ok_cnt = counts[expected]
    return ok_cnt / total, dict(counts)


def _strip_punct_token(tok: str) -> str:
    return re.sub(r"^[^\w\u0900-\u097f]+|[^\w\u0900-\u097f]+$", "", tok, flags=re.UNICODE)


def _classify_word_hinglish(raw_tok: str) -> str:
    tok = _strip_punct_token(raw_tok)
    if not tok or any(ch.isdigit() for ch in tok):
        return "u"
    if any(0x0900 <= ord(ch) <= 0x097F for ch in tok):
        return "hi"
    low = tok.lower()
    if len(low) <= 1:
        return "u"
    in_hi = low in HI_UR_ROMAN_LEXICON
    in_en = low in EN_CORE_LEXICON
    if in_hi and not in_en:
        return "hi"
    if in_en and not in_hi:
        return "en"
    if (
        re.search(
            r"(?:tion|tions|sion|sions|ment|ments|ness|ship|ships|able|ible|ously|ively|ally|"
            r"ular|ence|ance|ency|ancy|ity|ities|logy|graphic|ing|ings|ed|n't|'s|'re|'ve|'ll)$",
            low,
        )
        and len(low) >= 5
    ):
        return "en"
    if re.search(r"^(?:trans|inter|multi|over|under|out|pre|post|sub|super|auto|micro)[a-z]{4,}$", low):
        return "en"
    if re.search(r"(?:wala|wali|wale|iyat|iyan|iyon)$", low) and len(low) >= 5:
        return "hi"
    return "u"


def _classify_word_spanglish(raw_tok: str) -> str:
    tok = _strip_punct_token(raw_tok)
    if not tok or any(ch.isdigit() for ch in tok):
        return "u"
    if any(ch in ES_DIACRITICS for ch in tok):
        return "es"
    low = tok.lower()
    if low in ES_EN_COGNATES_NEUTRAL or (len(low) <= 1 and low not in ("y", "o")):
        return "u"
    in_es = low in ES_CORE_LEXICON
    in_en = low in EN_CORE_LEXICON
    if in_es and not in_en:
        return "es"
    if in_en and not in_es:
        return "en"
    if ES_SPANGLISH_ORTHO_RE.match(low):
        return "es"
    if low not in ES_EXACT_Y_WORDS and EN_SPANGLISH_ORTHO_RE.match(low):
        return "en"
    return "u"


def compute_cmi(text: str, mode: str) -> dict:
    """Compute Gamback and Das (2016) document-level Code-Mixing Index (CMI)."""
    if mode == "Hinglish":
        l1_name, l2_name, clf = "hi", "en", _classify_word_hinglish
    elif mode == "Spanglish":
        l1_name, l2_name, clf = "es", "en", _classify_word_spanglish
    else:
        raise ValueError(f"Unsupported CMI mode: {mode}")

    sents = split_sentences_multilingual(text) or [text]
    c_l1 = 0
    c_l2 = 0
    c_u = 0
    intra_switches = 0
    bilingual_sentences = 0

    for s in sents:
        s_tags: list[str] = []
        for tok in s.split():
            tag = clf(tok)
            if tag == l1_name:
                c_l1 += 1
                s_tags.append(tag)
            elif tag == l2_name:
                c_l2 += 1
                s_tags.append(tag)
            else:
                c_u += 1
        if l1_name in s_tags and l2_name in s_tags:
            bilingual_sentences += 1
        for a, b in itertools.pairwise(s_tags):
            if a != b:
                intra_switches += 1

    tagged = c_l1 + c_l2
    cmi = (1.0 - max(c_l1, c_l2) / tagged) if tagged > 0 else 0.0
    return {
        "mode": mode,
        "cmi": round(cmi, 4),
        f"words_{l1_name}": c_l1,
        f"words_{l2_name}": c_l2,
        "words_neutral": c_u,
        "words_tagged": tagged,
        "intra_sentential_switches": intra_switches,
        "bilingual_sentences": bilingual_sentences,
        "total_sentences": len(sents),
    }


def extract_registered_host(url_or_host: str) -> str:
    """Normalize a URL or hostname to its canonical domain host."""
    raw = (url_or_host or "").strip().lower()
    if not raw:
        return ""
    if "://" not in raw:
        raw = "https://" + raw
    parsed = urllib.parse.urlparse(raw)
    host = (parsed.hostname or "").lower().strip(".")
    for pref in ("www.", "m.", "mobile.", "amp.", "en.", "es.", "hi.", "ur."):
        if host.startswith(pref) and host.count(".") >= 2:
            host = host[len(pref) :]
    return host


def validate_romanized_south_asian(
    text: str, source_url: str = ""
) -> tuple[bool, list[str], dict]:
    """Validate authentic Romanized Hindi/Urdu prose and reject transliteration noise."""
    reasons: list[str] = []
    host = extract_registered_host(source_url) if source_url else ""
    if host and any(bad in host for bad in TRANSLIT_MIRROR_DOMAINS):
        reasons.append(f"blocked_translit_or_lyrics_host({host})")

    letters = [ch for ch in text if unicodedata.category(ch).startswith("L")]
    n_letters = max(1, len(letters))
    iso_count = sum(1 for ch in letters if ch in ISO15919_CHARS)
    iso_ratio = iso_count / n_letters
    if iso_ratio > 0.005:
        reasons.append(f"iso15919_macron_transliteration({iso_ratio:.4f})")

    latin_ratio, _ = check_script_ratio(text, "LATIN")
    if latin_ratio < 0.999:
        reasons.append(f"low_latin_script_ratio({latin_ratio:.4f}<0.999)")

    toks = [_strip_punct_token(w).lower() for w in text.split()]
    alpha_toks = [t for t in toks if t and any(c.isalpha() for c in t)]
    n_toks = max(1, len(alpha_toks))

    hi_ur_hits = sum(1 for t in alpha_toks if t in HI_UR_ROMAN_LEXICON)
    en_strict_hits = sum(1 for t in alpha_toks if t in EN_STRICT_FUNCTION)
    hi_ur_rate = hi_ur_hits / n_toks
    en_strict_rate = en_strict_hits / n_toks

    if hi_ur_rate < 0.14:
        reasons.append(f"low_roman_hi_ur_anchor_rate({hi_ur_rate:.3f}<0.14)")
    if en_strict_rate > 0.045:
        reasons.append(f"excess_english_function_drift({en_strict_rate:.3f}>0.045)")

    details = {
        "latin_ratio": round(latin_ratio, 4),
        "iso15919_ratio": round(iso_ratio, 5),
        "hi_ur_anchor_rate": round(hi_ur_rate, 4),
        "en_strict_function_rate": round(en_strict_rate, 4),
        "hi_ur_anchor_hits": hi_ur_hits,
        "alpha_tokens": len(alpha_toks),
    }
    return (len(reasons) == 0), reasons, details


def lint_document(
    text: str,
    *,
    slice_id: str = "",
    min_words: int = 240,
    max_words: int = 285,
    expected_credits: int = 3,
    min_sentences: int = 4,
    min_cmi: float = 0.20,
    source_url: str = "",
) -> LintResult:
    """Run deterministic multilingual prose-hygiene checks on a candidate document."""
    reasons: list[str] = []
    if not isinstance(text, str) or not text.strip():
        return LintResult(False, ["empty_text"], 0, 0, 0, 0, 0, 0, True, 0.0)

    is_nfc = text == unicodedata.normalize("NFC", text)
    if not is_nfc:
        reasons.append("not_unicode_nfc")
    if text != text.strip():
        reasons.append("leading_or_trailing_whitespace")
    if "\r" in text or "\t" in text or "\u00a0" in text:
        reasons.append("unnormalized_whitespace_char")
    if "\n\n\n" in text:
        reasons.append("triple_newline")

    w_ws = words_whitespace(text)
    c_tot = len(text)
    c_nws = chars_non_whitespace(text)
    creds = pangram_credits(text)

    if w_ws < min_words:
        reasons.append(f"under_min_words({w_ws}<{min_words})")
    if w_ws > max_words:
        reasons.append(f"over_max_words({w_ws}>{max_words})")
    if expected_credits > 0 and creds != expected_credits:
        reasons.append(f"wrong_pangram_credits({creds}!={expected_credits})")

    paras = [p for p in text.split("\n\n") if p]
    if not paras:
        reasons.append("no_paragraphs")
    for idx, p in enumerate(paras):
        if "\n" in p:
            reasons.append(f"para_{idx}:single_line_break_inside_paragraph")
        pw = words_whitespace(p)
        if pw < 12:
            reasons.append(f"para_{idx}:too_short({pw}w)")
        if not PARA_TERMINAL_RE.search(p.strip()):
            reasons.append(f"para_{idx}:missing_terminal_punctuation")

    sents = split_sentences_multilingual(text)
    if len(sents) < min_sentences:
        reasons.append(f"too_few_complete_sentences({len(sents)}<{min_sentences})")

    if URL_RE.search(text):
        reasons.append("contains_url_or_domain_path")
    if HTML_RE.search(text):
        reasons.append("contains_html_or_entity")
    if MARKDOWN_RE.search(text):
        reasons.append("contains_markdown")
    if CODE_MATH_RE.search(text):
        reasons.append("contains_code_table_or_latex")
    if LIST_LINE_RE.search(text):
        reasons.append("contains_list_marker")
    if LYRICS_CHAT_BOILER_RE.search(text):
        reasons.append("contains_lyrics_chat_or_boilerplate")
    if SLASH_VERSE_RE.search(text):
        reasons.append("contains_slash_verse_lines")
    if HASHTAG_HANDLE_RE.search(text):
        reasons.append("contains_social_handle_or_hashtag")
    if NSFW_OR_SEO_SPAM_RE.search(text):
        reasons.append("contains_nsfw_or_seo_spam")
    if GLUED_DOT_WORD_RE.search(text):
        reasons.append("contains_glued_period_or_bare_domain")
    if ELONGATED_OR_SPAM_PUNCT_RE.search(text):
        reasons.append("contains_chat_elongation_or_punct_spam")
    if any(
        len(_strip_punct_token(tok)) > 26 and _strip_punct_token(tok).isascii()
        for tok in text.split()
    ):
        reasons.append("contains_overlong_gibberish_ascii_token")

    if slice_id in ("Hinglish", "hin_Latn", "urd_Latn", "Spanglish"):
        low_set = {_strip_punct_token(w).lower() for w in text.split()}
        foreign_hits = low_set & NON_TARGET_LATIN_STOPWORDS
        if len(foreign_hits) >= 2:
            reasons.append(f"non_target_latin_contamination({sorted(foreign_hits)[:3]})")

    alpha_marks = sum(1 for ch in text if unicodedata.category(ch)[0] in ("L", "M"))
    if alpha_marks / max(1, c_nws) < 0.72:
        reasons.append(f"low_alphabetic_density({alpha_marks / max(1, c_nws):.3f}<0.72)")

    script_ratio = 1.0
    if slice_id in SLICE_EXPECTED_SCRIPT:
        exp_sc = SLICE_EXPECTED_SCRIPT[slice_id]
        script_ratio, _ = check_script_ratio(text, exp_sc)
        min_sc = 0.88 if slice_id in ("Hinglish", "Spanglish") else 0.94
        if script_ratio < min_sc:
            reasons.append(f"script_mismatch({slice_id}:{script_ratio:.3f}<{min_sc})")

    cmi_val: float | None = None
    cmi_info: dict | None = None
    if slice_id in ("Hinglish", "Spanglish"):
        cmi_info = compute_cmi(text, slice_id)
        cmi_val = float(cmi_info["cmi"])
        if cmi_val < min_cmi:
            reasons.append(f"cmi_below_threshold({cmi_val:.3f}<{min_cmi:.2f})")
        if int(cmi_info["words_tagged"]) < 45:
            reasons.append(f"too_few_language_tagged_words({cmi_info['words_tagged']}<45)")
        if (
            int(cmi_info["intra_sentential_switches"]) < 3
            or int(cmi_info["bilingual_sentences"]) < 2
        ):
            reasons.append("insufficient_intra_sentential_switching")

    rom_info: dict | None = None
    if slice_id in ("urd_Latn", "hin_Latn"):
        ok_rom, rom_reasons, rom_info = validate_romanized_south_asian(
            text, source_url=source_url
        )
        if not ok_rom:
            reasons.extend(rom_reasons)

    return LintResult(
        ok=(len(reasons) == 0),
        reasons=reasons,
        words_ws=w_ws,
        chars_total=c_tot,
        chars_non_ws=c_nws,
        pangram_credits=creds,
        n_paragraphs=len(paras),
        n_sentences=len(sents),
        is_nfc=is_nfc,
        primary_script_ratio=round(script_ratio, 4),
        cmi=cmi_val,
        cmi_details=cmi_info,
        romanized_details=rom_info,
    )


def check_batch_domain_caps(
    rows: list[dict],
    *,
    max_per_web_host: int = 3,
    curated_sources: tuple[str, ...] = ("google_dakshina", "xlsum", "wiki40b"),
) -> tuple[bool, list[str], dict[str, int]]:
    """Enforce per-host domain caps per slice and unique source document identifiers."""
    errors: list[str] = []
    host_counts: Counter[str] = Counter()
    slice_host_counts: Counter[tuple[str, str]] = Counter()
    seen_doc_ids: set[str] = set()

    for r in rows:
        doc_id = str(r.get("id") or "")
        src = str(r.get("source_corpus") or "").lower()
        src_doc_id = str(r.get("source_doc_id") or "")
        sl = str(r.get("slice_id") or r.get("language") or "all")
        url = str(r.get("source_url") or r.get("domain") or "")

        if src_doc_id:
            key_doc = f"{src}::{src_doc_id}"
            if key_doc in seen_doc_ids:
                errors.append(f"duplicate_source_doc_id({doc_id}:{key_doc})")
            seen_doc_ids.add(key_doc)

        if (
            r.get("role") == "ai"
            or r.get("label") == 1
            or any(cs in src for cs in curated_sources)
        ):
            continue

        host = extract_registered_host(url)
        if not host:
            errors.append(f"missing_web_host({doc_id})")
            continue
        host_counts[host] += 1
        slice_host_counts[(sl, host)] += 1
        if slice_host_counts[(sl, host)] > max_per_web_host:
            errors.append(
                f"domain_cap_exceeded(slice={sl},host={host},"
                f"count={slice_host_counts[(sl, host)]}>{max_per_web_host})"
            )

    return (len(errors) == 0), errors, dict(host_counts.most_common(30))
