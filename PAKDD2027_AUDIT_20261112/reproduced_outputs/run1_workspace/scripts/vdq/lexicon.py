"""Concept and routine-pattern lexicon (ruleset VDQ-QC-1.0.0).

Design rules, each a correction of a failure observed in the frozen lexicon
(scripts/event_recovery/paper_split/p2_a32_vietnamese_bridge.py):
  * Vietnamese terms are matched with exact diacritics (NFC); accent-optional character
    classes such as n[oổ] made the company name "No Va" match "nổ" (explode).
  * Every term is bounded by word boundaries, so "kho" (warehouse) no longer matches "khoản" (loan).
  * Concept presence alone does not decide primacy: subject (issuer vs insider), instrument
    (share vs warrant/right) and routine patterns are evaluated separately.
"""
from __future__ import annotations

import re
import unicodedata

FLAGS = re.IGNORECASE | re.UNICODE


def nfc(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", str(text or "")).split())


def _rx(*terms: str) -> re.Pattern:
    return re.compile(r"(?<!\w)(?:" + "|".join(terms) + r")(?!\w)", FLAGS)


# --- ontology concepts (frozen V7 automatic_high_confidence list) -----------------------
CONCEPTS: dict[str, re.Pattern] = {
    "BANKRUPTCY_OR_INSOLVENCY": _rx(r"bankrupt\w*", r"insolven\w*", r"pailit", r"PKPU", r"business rehabilitation",
                                    r"rehabilitation plan", r"receivership", r"liquidation", r"winding[- ]up", r"phá sản", r"giải thể"),
    "PAYMENT_DEFAULT": _rx(r"default\w*", r"failure to (?:pay|repay)", r"gagal bayar", r"chậm thanh toán",
                           r"mất khả năng thanh toán", r"không thanh toán"),
    "FORMAL_TRADING_SUSPENSION": _rx(r"suspension of trading", r"trading suspension", r"suspended from trading", r"suspensi",
                                     r"penghentian sementara perdagangan", r"tạm ngừng giao dịch", r"đình chỉ giao dịch",
                                     r"tạm dừng giao dịch", r"hủy niêm yết", r"delisting", r"termination of listing"),
    "PLANT_FIRE_OR_EXPLOSION": _rx(r"fire", r"explosion", r"kebakaran", r"ledakan", r"hỏa hoạn", r"cháy", r"vụ nổ", r"nổ"),
    "FACTORY_OR_MINE_SHUTDOWN": _rx(r"shut ?down", r"cessation of operations?", r"ngừng hoạt động", r"đóng cửa nhà máy"),
    "FORMAL_MERGER_OR_TAKEOVER": _rx(r"tender offer", r"takeover", r"take-over", r"merger", r"amalgamation", r"change of control",
                                     r"acquisition", r"acquire\w*", r"pengambilalihan", r"penggabungan", r"chào mua công khai",
                                     r"sáp nhập", r"hợp nhất", r"mua lại"),
    "REGULATORY_SANCTION_OR_PENALTY": _rx(r"sanction\w*", r"penalt\w*", r"blacklist", r"xử phạt", r"vi phạm hành chính"),
    "MATERIAL_LITIGATION_JUDGMENT": _rx(r"court", r"judg(?:e)?ment", r"arbitration", r"arbitral", r"lawsuit", r"litigation",
                                        r"tòa án", r"bản án", r"phán quyết", r"khởi kiện"),
    "RIGHTS_OFFERING": _rx(r"rights? issue", r"rights offering", r"HMETD", r"PMHMETD", r"[A-Z]{2,6}-R",
                           r"chào bán cổ phiếu cho cổ đông hiện hữu", r"quyền mua cổ phiếu"),
    "CAPITAL_REDUCTION": _rx(r"capital reduction", r"reduc\w* (?:the )?(?:registered |paid-up |issued )?capital",
                             r"reducing (?:the )?par value", r"giảm vốn(?: điều lệ)?", r"share withdrawal"),
    "CAPITAL_ACTION": _rx(r"capital increase", r"increase (?:of|in) (?:the )?(?:registered )?capital", r"par value", r"warrants?",
                          r"ESOP", r"issuance and offering", r"legal reserve", r"tăng vốn", r"phát hành thêm"),
    "CREDIT_RATING_ACTION": _rx(r"credit rating", r"rating", r"xếp hạng tín nhiệm"),
    "MATERIAL_CYBER_BREACH": _rx(r"cyber\w*", r"ransomware", r"hack\w*", r"data breach", r"tấn công mạng"),
}

# Frozen event family -> concepts that must appear for the family label to be supported.
FAMILY_REQUIRES: dict[str, tuple[str, ...]] = {
    "PLANT_FIRE_OR_EXPLOSION": ("PLANT_FIRE_OR_EXPLOSION",),
    "FORMAL_MERGER_OR_TAKEOVER": ("FORMAL_MERGER_OR_TAKEOVER",),
    "M_AND_A": ("FORMAL_MERGER_OR_TAKEOVER",),
    "SUSPENSION_LISTING": ("FORMAL_TRADING_SUSPENSION",),
    "REGULATORY_SANCTION_OR_PENALTY": ("REGULATORY_SANCTION_OR_PENALTY",),
    "REGULATORY": ("REGULATORY_SANCTION_OR_PENALTY", "FORMAL_TRADING_SUSPENSION"),
    "LEGAL_LITIGATION": ("MATERIAL_LITIGATION_JUDGMENT",),
    "DEFAULT_DISTRESS": ("BANKRUPTCY_OR_INSOLVENCY", "PAYMENT_DEFAULT"),
    "CREDIT_EVENT": ("CREDIT_RATING_ACTION",),
    "CAPITAL_REDUCTION": ("CAPITAL_REDUCTION",),
    "CAPITAL_ACTION": ("CAPITAL_REDUCTION", "CAPITAL_ACTION", "RIGHTS_OFFERING"),
    "CYBER_TECHNICAL": ("MATERIAL_CYBER_BREACH",),
    "RIGHTS_OFFERING": ("RIGHTS_OFFERING",),
}

# --- routine / subject / instrument patterns (frozen V7 routine_or_rejected list) ----------
INSIDER_SUBJECT = _rx(r"người nội bộ", r"người có liên quan", r"người CLQ", r"tổ chức có liên quan", r"tổ chức CLQ", r"NLQ", r"CLQ",
                      r"TCLQ", r"TCCLQ", r"cổ đông lớn", r"director'?s?", r"insiders?", r"substantial shareholders?",
                      r"major shareholders?", r"related part(?:y|ies)")
TRANSACTION = _rx(r"giao dịch", r"thực hiện quyền", r"bán quyền", r"kết quả giao dịch", r"dealings?", r"acquisition", r"disposal",
                  r"changes? in (?:securities )?holdings?", r"transactions?", r"Form 59")
WARRANT_INSTRUMENT = re.compile(r"(?<![A-Za-z0-9])[A-Z0-9]{2,10}-W\d+(?![A-Za-z0-9])|\bwarrants?\b|\bchứng quyền\b|\bcovered warrant\b", FLAGS)
RIGHTS_INSTRUMENT = re.compile(r"(?<![A-Za-z0-9])[A-Z]{2,6}-R(?![A-Za-z0-9])|\bHMETD\b")
LISTING_ADMIN = _rx(r"termination of listing", r"delist\w*", r"expir\w*", r"last trading", r"trading suspension", r"suspension",
                    r"hủy niêm yết", r"đáo hạn", r"ngừng giao dịch")
DEBT_DOC = _rx(r"khoản vay", r"các khoản đi vay", r"đi vay", r"vay vốn", r"huy động vốn", r"loans?", r"borrowings?",
               r"credit facilit(?:y|ies)", r"debentures?", r"trái phiếu", r"bonds?", r"bảo đảm cho các khoản")
RATING_AFFIRMATION = _rx(r"affirm\w*")
RESUMPTION = _rx(r"resum\w* (?:of )?trading", r"resume trading", r"lifting of (?:the )?suspension", r"giao dịch trở lại",
                 r"fulfillment of qualifications")
PLAN_WORDS = _rx(r"(?<!rehabilitation )(?<!business )plan",r"proposal", r"proposed", r"intention", r"rencana", r"kế hoạch", r"dự kiến", r"dự thảo")
DECISION_WORDS = _rx(r"resolution\w*", r"approv\w*", r"decision", r"nghị quyết", r"quyết định", r"thông qua", r"kết quả", r"result\w*",
                     r"announcement on", r"completion", r"order")
RECORD_DATE = _rx(r"ngày ĐKCC", r"ngày đăng ký cuối cùng", r"record date", r"book closing", r"deadline of trading")
ISSUER_RIGHTS_DECISION = _rx(r"chào bán cổ phiếu cho (?:CĐHH|cổ đông hiện hữu)", r"thực hiện quyền mua cổ phiếu chào bán", r"rights issue")


# Added in ruleset v1.1 (residual-failure cycle 1): disclosures reporting the outcome of, or clarifying, an earlier event
RESULT_OR_CLARIFICATION = _rx(r"báo cáo kết quả", r"kết quả", r"results?", r"completion", r"clarif\w*", r"additional information")


def concepts(text: str) -> list[str]:
    t = nfc(text)
    return sorted(c for c, rx in CONCEPTS.items() if rx.search(t))


def normalize_headline(text: str) -> str:
    """Normalization used for exact-duplicate detection (QC4 rule C1)."""
    t = nfc(text).lower()
    t = re.sub(r"\((?:edit template|edited|revised|amend\w*|correction)\)", " ", t)
    t = re.sub(r"[^\w]+", " ", t)
    return " ".join(t.split())


STOP = set("the of and for to in on a an by with from regarding về của và các cho việc thông báo cbtt báo cáo công ty cổ phần"
           " notification announcement disclosure information".split())


def tokens(text: str) -> set[str]:
    return {w for w in normalize_headline(text).split() if len(w) > 2 and w not in STOP and not w.isdigit()}


ENTITY_KEYS = [
    re.compile(r"cổ phiếu\s+([A-Z]{3})\b"),                      # VN tender-offer target ticker
    re.compile(r"Sor\s*Wor\.?\s*(\d+\s*/\s*\d{4})", re.I),         # Thai civil case number
    re.compile(r"([A-Z0-9]{2,10}-W\d+)"),                          # warrant code
    re.compile(r"Tender Offer of ((?:PT\s+)?(?:[A-Z][\w&.]*\s*){1,3})"),  # Indonesian tender-offer target
    re.compile(r"[Ss]hares? (?:in|of) ((?:[A-Z][\w&.]*\s+){1,3})"),       # acquisition target, first 3 capitalized tokens
]

SUBSIDIARY_CAPITAL_ACTION = re.compile(
    r"capital reduction of ((?:PT\s+)?(?:[A-Z][\w&.]*\s*){1,4})|giảm vốn(?: điều lệ)? tại (công ty [^,;]+)", re.I)


def entity_keys(text: str) -> set[str]:
    t = nfc(text)
    keys = set()
    for rx in ENTITY_KEYS:
        for m in rx.finditer(t):
            keys.add(re.sub(r"\s+", " ", m.group(1)).strip().upper())
    return keys
