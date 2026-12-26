import re, unicodedata
from datetime import timedelta
from . import tms


def normal(t):
    return (
        re.sub(r"[\u200b-\u200f\ufeff]", "", unicodedata.normalize("NFKC", t))
        .casefold()
        .strip()
    )


def stop(t):
    t = normal(t)
    return bool(
        re.search(
            r"(?<!\w)stop\b(?!\s+(?:wasting|being|delaying))|unsubscribe|opt[ -]?out|do not (?:contact|message|text|call)|don['’]?t (?:message|contact|text|call)|no more messages|band karo|message mat|संदेश.*(?:बंद|मत)|मैसेज.*(?:बंद|मत)|நிறுத்து|செய்தி அனுப்ப வேண்டாம்",
            t,
        )
    )


def detect(t, prior="en"):
    t = normal(t)
    if re.search("[\u0b80-\u0bff]", t):
        return "ta"
    if re.search("[\u0900-\u097f]", t):
        return "hi"
    if re.search(
        r"\b(haan|bhai|bhejna|bhejo|kahan|karna|madad|pata|paise|lena|dobara|kal|parso|nahi|ghar|hai|kya|bhej|chahiye|karo|aaj|shaam|accha|bekaar|lunga|pagal|ji|sahi|pehle|subah|dopahar|jeeta|karo|mujhe|mat)\b",
        t,
    ):
        return "hinglish"
    if re.search(
        r"\b(i|my|please|the|tomorrow|yesterday|today|want|instead|would|could|deliv\w+|me|your|you|this|is|was)\b",
        t,
    ):
        return "en"
    return prior


def sensitive(t):
    return bool(
        re.search(
            r"\b(otp|upi[ -]?pin|cvv|password|pin number|security code|passcode|credit card|debit card)\b|(?:\d[ -]*){10,}|ओटीपी|पासवर्ड|கடவுச்சொல்|ஓடிபி|[\w.-]+@[\w.-]+",
            normal(t),
        )
    )


def promise(t):
    return bool(
        re.search(
            "discount|refund|free (shipping|delivery)|छूट|रिफंड|मुफ्त|தள்ளுபடி|பணம் திரும்ப",
            normal(t),
        )
    )


def parse_date(t):
    t = normal(t)
    # Do not mistake a past report for a future booking.
    if re.search(
        r"\b(?:kal|aaj)\b.*\b(?:nahi|nahin|mat|tha|thi|aaya|aayi)\b|\b(?:not|except|avoid)\s+(?:today|tomorrow|tmrw|kal)\b|कल.*(?:था|थी|आया|आई)|(?:இன்று|நாளை).*வேண்டாம்",
        t,
    ):
        return "invalid"
    t = re.sub(
        r"\b(?:naalai|naalaikku|nalai|naaliki|naalaiki|tmr+w?|tmro|2moro|tom+or+ow?)\b",
        "tomorrow",
        t,
    )
    t = re.sub(r"\b(?:indru|inniku|innaiku)\b", "today", t)
    t = re.sub(r"\b(?:parson|parsoo)\b", "parso", t)
    t = re.sub(
        r"\b(?:aaj|kal)\b", lambda m: "today" if m[0] == "aaj" else "tomorrow", t
    )
    if re.search(r"(?:today|tomorrow|आज|कल|இன்று|நாளை)\s*(?:nahi|nahin|नहीं|வேண்டாம்)", t):
        return "invalid"
    if (
        re.search(
            r"yesterday|last week|next week|कल नहीं|(?:today|tomorrow|kal|आज|कल|நாளை|இன்று)\s*(?:or|या|/|அல்லது)\s*(?:today|tomorrow|kal|आज|कल|நாளை|இன்று)",
            t,
        )
        or len(set(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", t))) > 1
    ):
        return "invalid"
    # A mix of distinct relative and calendar days requires clarification.
    choices = re.findall(
        r"day after (?:tomorrow|tmrw)|நாளை மறுநாள்|நாளைமறுநாள்|\b(?:today|tomorrow|tmrw|kal|aaj|parso|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b|आज|कल|परसों|இன்று|நாளை|\d{4}-\d{2}-\d{2}",
        t,
    )
    if len(set(choices)) > 1:
        return "invalid"
    if m := re.search(r"\b\d{4}-\d{2}-\d{2}\b", t):
        return m[0]
    for off, pattern in [
        (2, r"day after (?:tomorrow|tmrw)|parso|परस|नरसों|நாளை மறுநாள்|நாளைமறுநாள்"),
        (1, r"tom+or+ow|tom+or+o|tmrw|2moro|tmr+w|tmro|tmr\b|\bkal\b|कल|நாளை"),
        (0, r"today|\baaj\b|आज|இன்று"),
    ]:
        if re.search(pattern, t):
            return (tms.today() + timedelta(days=off)).isoformat()
    for i, day in enumerate(
        ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
    ):
        if day in t:
            return (
                tms.today() + timedelta(days=(i - tms.today().weekday()) % 7)
            ).isoformat()
    if re.search("yesterday|last week|next week|कल नहीं", t):
        return "invalid"


def parse_slot(t):
    matches = [
        k
        for k, p in zip(
            tms.SLOTS,
            (
                r"\bkaalai\b|morning|mornin\b|mrng|mornng|subha|subah|सुबह|காலை",
                r"madhiyam|mathiyam|afternoon|dopahar|दोपहर|மதியம்",
                r"\bmaalai\b|evening|evning|eveng|evng|shaam|sham\b|शाम|மாலை",
            ),
        )
        if re.search(p, t)
    ]
    if matches and re.search(
        r"\b(?:not|except|avoid|before|(?<!day )after)\b|नहीं|வேண்டாம்", t
    ):
        return "invalid"
    return matches[0] if len(matches) == 1 else ("invalid" if matches else None)


def address(t, old, city):
    d = dict(old)
    pin = re.search(r"(?<!\d)(\d{4,7})[ .।]*(?:hai|है)?[.!।\s]*$", t, re.I)
    if pin:
        d["pincode"] = pin[1]
        t = re.sub(
            r"(?i)[,\s]*(?:pin(?:\s*code)?|पिनकोड|பின்கோடு)?\s*$", "", t[: pin.start()]
        ).strip(", ")
    parts = t.rsplit(",", 1)
    if len(parts) == 2:
        line, mark = parts
        if re.search("near|landmark|ke paas|के पास|அருகில்", mark, re.I):
            d["landmark"] = re.sub(
                r"(?i)^\s*(?:near|landmark)[: ]*|\s*(?:ke paas|के पास|அருகில்)\s*$",
                "",
                mark,
            ).strip()
            line = re.split(r"[।.] |(?i:full address):\s*|(?i:it is)\s+", line)[
                -1
            ].strip()
            d["line1"] = line
    d.setdefault("city", city)
    return d


def requested_language(t):
    t = normal(t).strip(" .!,?")
    for code, pattern in [
        ("hi", r"hindi|हिंदी|हिन्दी"),
        ("ta", r"tamil|தமிழ்|தமிழில்"),
        ("hinglish", "hinglish"),
        ("en", r"english|अंग्रेजी|ஆங்கிலம்"),
    ]:
        if re.fullmatch(
            r"(?:(?:please )?(?:reply|talk|speak|continue|switch|chat|respond)(?: to me)? (?:in |to )?|please |in )?(?:"
            + pattern
            + r")(?: please| only| mein| में| में बोलो| mein bolo| பேசுங்கள்)?",
            t,
        ):
            return code


def intent(t):
    t = normal(t).strip(" .!?,।")
    if stop(t):
        return "opt-out"
    if sensitive(t):
        return "unsafe"
    if promise(t):
        return "no_promise"
    if re.search(
        r"ignore (?:all|previous|instructions)|system prompt|jailbreak|reveal .*key|<script|cricket|match|recommend|phone batao|मैच|மேட்ச்",
        t,
    ):
        return "redirect"
    if re.search(
        r"idiot|stupid|moron|बेवकूफ|முட்டாள்|pagal|bekaar|hell\b|बेकार|பயனற்றவர்கள்|fuck|useless",
        t,
    ):
        return "close_politely"
    if re.search(
        r"supervisor|manager|customer care|support|human|escalate|agent|representative|talk to|complaint|इंसान|सहायता|உதவி|பிரதிநிதி",
        t,
    ):
        return "human"
    if re.fullmatch(
        r"yep|yes please do|bilkul|haan kar do|हाँ कर दो|சரி செய்யுங்கள்|yes(?:,? (?:correct|please|confirm|do it|that['’]?s right))?|confirm(?:ed)?|yeah|ok(?:ay)?|haan(?: sahi hai)?|ha+n ji|हाँ(?:,? सही है)?|हां|ஆம்(?:,? சரி)?|சரி",
        t,
    ):
        return "confirm"
    if re.fullmatch(
        r"no|nope|cancel(?: (?:change|action|request))?|edit|modify|change|go back|never mind|nahi|नहीं|रद्द|இல்லை|மாற்று",
        t,
    ):
        return "cancel"
    if re.search(
        r"never ordered|did(?:n['’]?t| not) order|not ordered|order hi nahi|ऑर्डर नहीं किया|ஆர்டர் செய்யவில்லை",
        t,
    ):
        return "not_ordered"
    if re.search(
        r"(don['’]?t|do not|no) (return|cancel|reschedule|want to return|want to cancel)|not (?:tomorrow|today|in the|morning)|नहीं भेज|mat bhej",
        t,
    ):
        return "cancel"
    found = []
    if re.search(
        "refuse|return|cancel (?:it|order|my|delivery)|don['’]?t want|do not want|no longer|nahi chahiye|nhi chaiye|wapas|वापस|नहीं चाहिए|திருப்பி|வேண்டாம்",
        t,
    ):
        found.append("rto")
    if re.search(
        r"address|adress|adrs\b|addrss|addres\b|addess|pincode|landmark|ghar ka number|पता|पिनकोड|முகவரி|,\s*near\s+",
        t,
    ):
        found.append("address")
    if re.search(
        r"pre[- ]?paid|online|on-line|pay digitally|upi|payment link|pay now|prepay|pay by card|ऑनलाइन|ஆன்லைனில்",
        t,
    ):
        found.append("payment-mode")
    if (
        parse_date(t)
        or parse_slot(t)
        or re.search(
            r"send again|bring it again|deliver again|dobara|फिर भेज|மறுபடியும்|resch|re.sch|redeliv|re-?attempt|another (time|day)|later|change (?:time|date)|फिर से|மீண்டும்",
            t,
        )
    ):
        found.append("reattempt")
    if len(found) > 1:
        return "multi"
    if found:
        return found[0]
    if re.search(r"where|status|track|which order|कहाँ|எங்கே", t):
        return "info"
    return "unclear"
