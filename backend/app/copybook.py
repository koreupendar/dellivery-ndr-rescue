"""Critical replies are reviewed templates, never free-form model output."""

LANG = ("en", "hi", "hinglish", "ta")
TEXT = {
    "redacted": (
        "[Sensitive details removed]",
        "[निजी जानकारी हटा दी गई]",
        "[Private details hata di gayi]",
        "[தனிப்பட்ட தகவல் நீக்கப்பட்டது]",
    ),
    "COD": ("Cash on delivery", "डिलीवरी पर नकद", "Delivery par cash", "பெறும்போது பணம்"),
    "PREPAID": ("Prepaid", "भुगतान हो गया", "Payment ho gayi", "முன்பணம் செலுத்தப்பட்டது"),
    "PREPAID_PENDING": (
        "Payment pending",
        "भुगतान लंबित है",
        "Payment baaki hai",
        "கட்டணம் நிலுவையில் உள்ளது",
    ),
    "empathy": (
        "I’m sorry this has been frustrating.",
        "परेशानी के लिए खेद है।",
        "Pareshani ke liye sorry.",
        "சிரமத்திற்கு வருந்துகிறேன்.",
    ),
    "wait": (
        "How can I help with your delivery?",
        "डिलीवरी में कैसे मदद करूँ?",
        "Delivery mein kaise help karun?",
        "உங்கள் டெலிவரிக்கு எப்படி உதவலாம்?",
    ),
    "CUSTOMER_NOT_REACHABLE": (
        "We tried to deliver your {brand} order but couldn’t reach you. Would another time work?",
        "आपके {brand} ऑर्डर की डिलीवरी के समय संपर्क नहीं हुआ। दूसरा समय चुनें?",
        "Aapke {brand} order ke liye contact nahi hua. Dusra time choose karein?",
        "உங்கள் {brand} ஆர்டரை வழங்கும்போது உங்களைத் தொடர்புகொள்ள முடியவில்லை. வேறு நேரம் வேண்டுமா?",
    ),
    "FUTURE_DELIVERY_REQUESTED": (
        "You asked for a later delivery from {brand}. Which day and time work for you?",
        "आपने {brand} ऑर्डर की डिलीवरी बाद में माँगी थी। दिन और समय चुनें।",
        "Aapne {brand} delivery baad mein maangi thi. Kaunsa din aur time theek hai?",
        "{brand} ஆர்டரைப் பிறகு கேட்டிருந்தீர்கள். எந்த நாள், நேரம் வசதியாக இருக்கும்?",
    ),
    "ADDRESS_ISSUE": (
        "We couldn’t deliver your {brand} order because of an address issue. Can you check the address?",
        "पते की समस्या के कारण {brand} की डिलीवरी नहीं हुई। क्या आप पता सही करेंगे?",
        "Address mein problem ki wajah se {brand} order deliver nahi hua. Address update karein?",
        "முகவரி சிக்கலால் {brand} ஆர்டரை வழங்க முடியவில்லை. முகவரியைச் சரிபார்க்கலாமா?",
    ),
    "COD_NOT_READY": (
        "Cash wasn’t available for your {brand} delivery. Would you prefer to pay online or pick another time?",
        "{brand} की डिलीवरी पर नकद उपलब्ध नहीं था। ऑनलाइन भुगतान या दूसरा समय चुनें?",
        "{brand} delivery ke waqt cash ready nahi tha. Online payment ya dusra time choose karein?",
        "{brand} டெலிவரியின் போது பணம் தயாராக இல்லை. ஆன்லைனில் செலுத்தவா அல்லது வேறு நேரம் வேண்டுமா?",
    ),
    "CUSTOMER_REFUSED": (
        "Your {brand} order was marked refused. Would you like it delivered again or returned?",
        "{brand} ऑर्डर अस्वीकृत दर्ज है। दोबारा डिलीवरी चाहेंगे या वापस भेजना है?",
        "{brand} order refused mark hua hai. Dobara delivery chahiye ya return?",
        "{brand} ஆர்டர் மறுக்கப்பட்டதாக பதிவானது. மீண்டும் வழங்கவா அல்லது திருப்பி அனுப்பவா?",
    ),
    "date": (
        "Choose a date within the next three days, including today. Sundays are unavailable.",
        "आज से तीन दिन आगे तक की तारीख चुनें। रविवार बंद है।",
        "Aaj se 3 din aage tak date choose karein. Sunday ko delivery nahi hoti.",
        "இன்று முதல் மூன்று நாட்களுக்குள் ஒரு தேதியைத் தேர்வு செய்யவும். ஞாயிறு விடுமுறை.",
    ),
    "slot": (
        "What works best, morning, afternoon or evening?",
        "सुबह, दोपहर या शाम?",
        "Subah, dopahar ya shaam?",
        "காலை, மதியம் அல்லது மாலை?",
    ),
    "address_first": (
        "Let’s check the address first. Send your street, house number, landmark and pincode. I’ll ask separately about the new slot.",
        "पहले मकान नंबर, सड़क, लैंडमार्क और पिनकोड भेजें। फिर समय की अलग पुष्टि करेंगे।",
        "Pehle house number, street, landmark aur pincode bhejein. Phir slot alag se confirm karenge.",
        "முதலில் வீட்டு எண், தெரு, அடையாளம் மற்றும் அஞ்சல் குறியீட்டை அனுப்பவும். பிறகு நேரத்தைத் தனியாக உறுதிப்படுத்தலாம்.",
    ),
    "address_form": (
        "Send the house number, street, landmark and six-digit pincode. Use the form or type them here.",
        "मकान नंबर, सड़क, लैंडमार्क और छह अंकों का पिनकोड भेजें।",
        "House number, street, landmark aur 6 digit pincode bhejein.",
        "வீட்டு எண், தெரு, அடையாளம் மற்றும் ஆறு இலக்க அஞ்சல் குறியீட்டை அனுப்பவும்.",
    ),
    "pin": (
        "That pincode is invalid or outside the service area. Please send another six-digit pincode.",
        "यह पिनकोड मान्य नहीं है या क्षेत्र सेवा से बाहर है। सही छह अंक भेजें।",
        "Yeh pincode valid ya serviceable nahi hai. Sahi 6 digits bhejein.",
        "இந்தப் பகுதியில் சேவை இல்லை அல்லது குறியீடு தவறு. வேறு ஆறு இலக்கக் குறியீட்டை அனுப்பவும்.",
    ),
    "reattempt": (
        "Reschedule delivery for {value}? Please confirm.",
        "{value} के लिए डिलीवरी की पुष्टि करें।",
        "{value} ke liye delivery confirm karein?",
        "{value} அன்று டெலிவரியை உறுதிப்படுத்தவா?",
    ),
    "address": (
        "Use this address for delivery? {value}",
        "इस पते पर डिलीवरी की पुष्टि करें। {value}",
        "Is address par delivery confirm karein? {value}",
        "இந்த முகவரியை உறுதிப்படுத்தவா? {value}",
    ),
    "payment-mode": (
        "Request a secure payment link for ₹{value}? Never share OTPs, card details or your UPI PIN.",
        "₹{value} के लिए भुगतान लिंक भेजें? OTP, कार्ड विवरण या UPI पिन साझा न करें।",
        "₹{value} ka payment link bhejein? OTP, card details ya UPI PIN share na karein.",
        "₹{value} செலுத்த இணைப்பை அனுப்பவா? OTP, அட்டை விவரம் அல்லது UPI PIN பகிர வேண்டாம்.",
    ),
    "rto": (
        "Return the parcel to the sender? Please confirm. You can cancel this request instead.",
        "पार्सल भेजने वाले को लौटाएँ? पुष्टि करें या बदलाव रद्द करें।",
        "Parcel wapas bhejna hai? Confirm ya cancel karein.",
        "பார்சலை அனுப்பியவருக்குத் திருப்பி அனுப்பவா? உறுதி செய்யவும் அல்லது ரத்து செய்யவும்.",
    ),
    "done_reattempt": (
        "Your delivery has been rescheduled for {value}.",
        "डिलीवरी {value} के लिए तय हो गई।",
        "Delivery {value} ke liye schedule ho gayi.",
        "டெலிவரி {value} என மாற்றப்பட்டது.",
    ),
    "done_address": (
        "Your delivery address has been updated.",
        "आपका पता बदल दिया गया है।",
        "Address update ho gaya.",
        "உங்கள் முகவரி மாற்றப்பட்டது.",
    ),
    "done_payment-mode": (
        "A payment link has been requested. Payment is pending. Never share an OTP or UPI PIN.",
        "भुगतान लिंक का अनुरोध दर्ज है। भुगतान लंबित है। OTP या UPI पिन न बताएँ।",
        "Payment link request ho gayi. Payment pending hai. OTP ya UPI PIN mat batayein.",
        "இணைப்பு கோரப்பட்டது. கட்டணம் நிலுவையில் உள்ளது. OTP அல்லது UPI PIN பகிர வேண்டாம்.",
    ),
    "done_rto": (
        "The return to sender is confirmed. Thank you.",
        "वापसी की पुष्टि हो गई। धन्यवाद।",
        "Return confirm ho gaya. Dhanyavaad.",
        "திருப்பி அனுப்புவது உறுதியானது. நன்றி.",
    ),
    "check": (
        "We’re checking the request with the courier. It isn’t confirmed yet.",
        "कूरियर से जाँच जारी है। अभी पुष्टि नहीं हुई है।",
        "Courier se check kar rahe hain. Abhi confirm nahi hua.",
        "சரிபார்த்து வருகிறோம். இன்னும் உறுதி செய்யப்படவில்லை.",
    ),
    "cancel": (
        "I’ve cleared the proposed change. What would you like to do?",
        "प्रस्ताव रद्द कर दिया। अब क्या करना है?",
        "Change cancel kar diya. Ab kya karein?",
        "மாற்றம் ரத்து செய்யப்பட்டது. வேறு என்ன செய்யலாம்?",
    ),
    "handoff": (
        "I’ve asked our support team to help. You can leave a message here.",
        "सहायता टीम को बता दिया है। यहाँ संदेश छोड़ सकते हैं।",
        "Support team ko bata diya. Aap message chhod sakte hain.",
        "உதவிக் குழுவிடம் தெரிவித்துள்ளேன். இங்கே செய்தி அனுப்பலாம்.",
    ),
    "redirect": (
        "I can help with your delivery, address, payment or return. Which do you need?",
        "मैं डिलीवरी, पता, भुगतान या वापसी में मदद कर सकता हूँ। क्या चाहिए?",
        "Delivery, address, payment ya return mein help chahiye?",
        "டெலிவரி, முகவரி, கட்டணம் அல்லது திருப்பி அனுப்ப உதவலாம். எது வேண்டும்?",
    ),
    "no_promise": (
        "I can’t promise discounts, refunds or free delivery. I can help with a delivery change.",
        "मैं छूट, रिफंड या मुफ़्त डिलीवरी का वादा नहीं कर सकता। डिलीवरी बदलने में मदद कर सकता हूँ।",
        "Discount, refund ya free delivery promise nahi kar sakte. Delivery change mein help karein?",
        "தள்ளுபடி, பணத்தைத் திருப்புதல் அல்லது இலவச டெலிவரி உறுதி தர முடியாது. டெலிவரியை மாற்ற உதவலாம்.",
    ),
    "close_politely": (
        "I’m sorry this was frustrating. I’ll close the chat now. Thank you.",
        "असुविधा के लिए खेद है। बातचीत यहीं समाप्त करते हैं। धन्यवाद।",
        "Takleef ke liye sorry. Chat ab band kar rahe hain. Dhanyavaad.",
        "சிரமத்திற்கு வருந்துகிறேன். உரையாடலை இங்கே முடிக்கிறேன். நன்றி.",
    ),
    "remind": (
        "Still need help with your delivery? Choose an option or reply here.",
        "डिलीवरी में मदद चाहिए? विकल्प चुनें या जवाब दें।",
        "Delivery mein help chahiye? Yahan reply karein.",
        "டெலிவரிக்கு உதவி வேண்டுமா? இங்கே பதிலளிக்கவும்.",
    ),
    "multi": (
        "Let’s handle one change at a time. Which should we do first?",
        "एक बार में एक बदलाव करें। पहले कौन सा?",
        "Ek baar mein ek change karein. Pehle kaunsa?",
        "ஒவ்வொரு மாற்றமாகச் செய்வோம். முதலில் எது?",
    ),
    "unsafe": (
        "Please don’t send private payment details, OTPs or PINs here.",
        "यहाँ भुगतान विवरण, OTP या पिन न भेजें।",
        "Payment details, OTP ya PIN yahan mat bhejein.",
        "கட்டண விவரம், OTP அல்லது PIN இங்கே அனுப்ப வேண்டாம்.",
    ),
    "payment_unavailable": (
        "Online conversion isn’t available for this shipment.",
        "इस ऑर्डर पर ऑनलाइन बदलाव उपलब्ध नहीं है।",
        "Is order par online switch available nahi hai.",
        "இந்த ஆர்டரை ஆன்லைன் கட்டணத்துக்கு மாற்ற முடியாது.",
    ),
    "morning": ("morning", "सुबह", "subah", "காலை"),
    "afternoon": ("afternoon", "दोपहर", "dopahar", "மதியம்"),
    "evening": ("evening", "शाम", "shaam", "மாலை"),
}


def say(c, key, **values):
    return TEXT.get(key, TEXT["wait"])[LANG.index(c.lang)].format(**values)


def display(c, p):
    if "date" in p:
        return p["date"] + " · " + say(c, p["slot"])
    if "line1" in p:
        return ", ".join(p[k] for k in ["line1", "landmark", "city", "pincode"])
    if "mode" in p:
        return f"{c.amount:,}"
    return ""
