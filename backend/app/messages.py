"""All user-facing bot text, in English, Hindi and Marathi.

Hindi and Marathi strings should be reviewed by a native speaker before launch.
Missing translations fall back to English.
"""

from .detection.engine import Verdict

LANGS = ("en", "hi", "mr")

RISK_LABEL = {
    "high": {
        "en": "🔴 HIGH RISK: this looks like a scam",
        "hi": "🔴 बहुत ज़्यादा खतरा: यह धोखाधड़ी लगती है",
        "mr": "🔴 जास्त धोका: ही फसवणूक वाटते",
    },
    "medium": {
        "en": "🟠 BE CAREFUL: some scam signs found",
        "hi": "🟠 सावधान: धोखाधड़ी के कुछ संकेत मिले",
        "mr": "🟠 सावध राहा: फसवणुकीची काही लक्षणे आढळली",
    },
    "low": {
        "en": "🟢 No known scam signs found",
        "hi": "🟢 धोखाधड़ी के कोई जाने-पहचाने संकेत नहीं मिले",
        "mr": "🟢 फसवणुकीची ओळखीची लक्षणे आढळली नाहीत",
    },
}

CATEGORY = {
    "electricity_bill": {"en": "Fake electricity bill", "hi": "नकली बिजली बिल", "mr": "बनावट वीज बिल"},
    "kyc_update": {"en": "Fake KYC update", "hi": "नकली KYC अपडेट", "mr": "बनावट KYC अपडेट"},
    "digital_arrest": {
        "en": "Fake police / digital arrest",
        "hi": "नकली पुलिस / डिजिटल अरेस्ट",
        "mr": "बनावट पोलीस / डिजिटल अटक",
    },
    "otp_request": {"en": "OTP theft", "hi": "OTP चोरी", "mr": "OTP चोरी"},
    "upi_fraud": {"en": "UPI fraud", "hi": "UPI धोखाधड़ी", "mr": "UPI फसवणूक"},
    "lottery_prize": {"en": "Fake lottery or prize", "hi": "नकली लॉटरी या इनाम", "mr": "बनावट लॉटरी किंवा बक्षीस"},
    "job_task": {"en": "Fake job or task scam", "hi": "नकली नौकरी / टास्क स्कैम", "mr": "बनावट नोकरी / टास्क स्कॅम"},
    "investment": {"en": "Fake investment", "hi": "नकली निवेश", "mr": "बनावट गुंतवणूक"},
    "courier": {"en": "Fake courier or parcel", "hi": "नकली कूरियर / पार्सल", "mr": "बनावट कुरिअर / पार्सल"},
    "relative_emergency": {
        "en": "Fake relative asking for money",
        "hi": "रिश्तेदार बनकर पैसे माँगना",
        "mr": "नातेवाईक असल्याचे भासवून पैसे मागणे",
    },
    "blackmail": {"en": "Blackmail", "hi": "ब्लैकमेल", "mr": "ब्लॅकमेल"},
    "loan_app": {"en": "Fake loan app", "hi": "नकली लोन ऐप", "mr": "बनावट कर्ज ॲप"},
    "bank_rewards": {"en": "Fake reward points", "hi": "नकली रिवॉर्ड पॉइंट्स", "mr": "बनावट रिवॉर्ड पॉइंट्स"},
    "tax_refund": {"en": "Fake tax refund", "hi": "नकली टैक्स रिफंड", "mr": "बनावट कर परतावा"},
    "traffic_challan": {"en": "Fake traffic challan", "hi": "नकली ट्रैफिक चालान", "mr": "बनावट ट्रॅफिक चलान"},
    "remote_access": {"en": "Screen-sharing app trap", "hi": "स्क्रीन-शेयरिंग ऐप का जाल", "mr": "स्क्रीन-शेअरिंग ॲपचा सापळा"},
    "suspicious_link": {"en": "Suspicious link", "hi": "संदिग्ध लिंक", "mr": "संशयास्पद लिंक"},
    "malicious_app": {"en": "Harmful app download", "hi": "खतरनाक ऐप डाउनलोड", "mr": "धोकादायक ॲप डाउनलोड"},
    "phishing": {"en": "Phishing", "hi": "फिशिंग", "mr": "फिशिंग"},
    "unknown": {"en": "General", "hi": "सामान्य", "mr": "सामान्य"},
}

REASON = {
    "electricity_disconnect": {
        "en": "Electricity boards never cut power over SMS or WhatsApp and never ask you to call a mobile number.",
        "hi": "बिजली विभाग SMS या WhatsApp पर बिजली काटने की धमकी नहीं देता और मोबाइल नंबर पर कॉल करने को नहीं कहता।",
        "mr": "वीज मंडळ SMS किंवा WhatsApp वर वीज तोडण्याची धमकी देत नाही आणि मोबाइल नंबरवर फोन करायला सांगत नाही.",
    },
    "kyc_block": {
        "en": "Banks don't block accounts over a message. KYC is updated only in the bank app or branch.",
        "hi": "बैंक मैसेज भेजकर खाता बंद नहीं करते। KYC सिर्फ़ बैंक ऐप या शाखा में अपडेट होता है।",
        "mr": "बँक मेसेज पाठवून खाते बंद करत नाही. KYC फक्त बँकेच्या ॲपमध्ये किंवा शाखेत अपडेट होते.",
    },
    "digital_arrest": {
        "en": "Police, CBI or customs never arrest anyone on a video call or ask for money to close a case.",
        "hi": "पुलिस, CBI या कस्टम कभी वीडियो कॉल पर गिरफ्तारी नहीं करते और केस बंद करने के लिए पैसे नहीं माँगते।",
        "mr": "पोलीस, CBI किंवा कस्टम कधीही व्हिडिओ कॉलवर अटक करत नाहीत आणि केस बंद करण्यासाठी पैसे मागत नाहीत.",
    },
    "otp_request": {
        "en": "It asks for an OTP. Nobody genuine ever needs your OTP.",
        "hi": "इसमें OTP माँगा गया है। कोई भी असली व्यक्ति आपका OTP नहीं माँगता।",
        "mr": "यात OTP मागितला आहे. खरा कोणीही तुमचा OTP मागत नाही.",
    },
    "upi_pin_to_receive": {
        "en": "You never need to enter a UPI PIN or scan a QR code to receive money.",
        "hi": "पैसे पाने के लिए कभी UPI PIN डालने या QR कोड स्कैन करने की ज़रूरत नहीं होती।",
        "mr": "पैसे मिळवण्यासाठी UPI PIN टाकण्याची किंवा QR कोड स्कॅन करण्याची कधीच गरज नसते.",
    },
    "lottery_prize": {
        "en": "A prize you never entered for, which needs a fee to claim, is always fake.",
        "hi": "जिस इनाम के लिए आपने हिस्सा ही नहीं लिया और जिसके लिए फीस माँगी जाए, वह हमेशा नकली होता है।",
        "mr": "ज्या बक्षिसासाठी तुम्ही भाग घेतला नाही आणि ज्यासाठी फी मागितली जाते, ते नेहमी खोटे असते.",
    },
    "task_job": {
        "en": "Easy money for liking videos or doing tasks is a known trap. They later ask you to deposit money.",
        "hi": "वीडियो लाइक करके या टास्क करके आसान कमाई एक जाना-माना जाल है। बाद में पैसे जमा करवाते हैं।",
        "mr": "व्हिडिओ लाईक करून किंवा टास्क करून सोपी कमाई हा ओळखीचा सापळा आहे. नंतर पैसे भरायला सांगतात.",
    },
    "investment_returns": {
        "en": "Guaranteed or very high returns are a classic investment scam sign.",
        "hi": "गारंटीड या बहुत ज़्यादा मुनाफ़ा निवेश धोखाधड़ी का पक्का संकेत है।",
        "mr": "हमखास किंवा खूप जास्त परतावा हे गुंतवणूक फसवणुकीचे ठळक लक्षण आहे.",
    },
    "courier_customs": {
        "en": "Fake 'parcel held' messages are used to steal money or details.",
        "hi": "'पार्सल रुका है' वाले नकली मैसेज पैसे या जानकारी चुराने के लिए भेजे जाते हैं।",
        "mr": "'पार्सल अडकले आहे' असे खोटे मेसेज पैसे किंवा माहिती चोरण्यासाठी पाठवले जातात.",
    },
    "relative_new_number": {
        "en": "Someone claims to be family on a new number. Call the person on their old number first.",
        "hi": "कोई नए नंबर से रिश्तेदार होने का दावा कर रहा है। पहले उनके पुराने नंबर पर फ़ोन करें।",
        "mr": "कोणी नवीन नंबरवरून नातेवाईक असल्याचे सांगत आहे. आधी त्यांच्या जुन्या नंबरवर फोन करा.",
    },
    "sextortion": {
        "en": "This is blackmail. Don't pay. Paying only leads to more demands.",
        "hi": "यह ब्लैकमेल है। पैसे न दें। पैसे देने पर माँगें और बढ़ती हैं।",
        "mr": "हे ब्लॅकमेल आहे. पैसे देऊ नका. पैसे दिल्यावर मागण्या वाढतच जातात.",
    },
    "instant_loan": {
        "en": "Instant loans with no documents often come from illegal apps that misuse your contacts.",
        "hi": "बिना कागज़ के तुरंत लोन अक्सर गैरकानूनी ऐप्स से आते हैं जो आपके कॉन्टैक्ट्स का गलत इस्तेमाल करते हैं।",
        "mr": "कागदपत्रांशिवाय झटपट कर्ज बहुतेक बेकायदेशीर ॲप्सकडून येते, जे तुमच्या संपर्कांचा गैरवापर करतात.",
    },
    "army_buyer_qr": {
        "en": "Fake 'army officer' buyers send QR codes that take money instead of paying you.",
        "hi": "नकली 'आर्मी ऑफिसर' खरीदार QR कोड भेजते हैं जो पैसे देने की जगह आपके पैसे ले लेता है।",
        "mr": "बनावट 'आर्मी ऑफिसर' खरेदीदार QR कोड पाठवतात, जो पैसे देण्याऐवजी तुमचे पैसे घेतो.",
    },
    "reward_points_expiry": {
        "en": "Fake 'reward points expiring' links steal card details.",
        "hi": "'रिवॉर्ड पॉइंट्स खत्म हो रहे हैं' वाले नकली लिंक कार्ड की जानकारी चुराते हैं।",
        "mr": "'रिवॉर्ड पॉइंट्स संपत आहेत' अशा खोट्या लिंक कार्डची माहिती चोरतात.",
    },
    "tax_refund": {
        "en": "Tax refunds go straight to your bank account. The tax department doesn't send refund links.",
        "hi": "टैक्स रिफंड सीधे बैंक खाते में आता है। आयकर विभाग रिफंड लिंक नहीं भेजता।",
        "mr": "कर परतावा थेट बँक खात्यात येतो. आयकर विभाग परताव्याची लिंक पाठवत नाही.",
    },
    "fake_challan": {
        "en": "Real challans are paid only on parivahan.gov.in, not through links in messages.",
        "hi": "असली चालान सिर्फ़ parivahan.gov.in पर भरा जाता है, मैसेज के लिंक से नहीं।",
        "mr": "खरे चलान फक्त parivahan.gov.in वर भरले जाते, मेसेजमधील लिंकवरून नाही.",
    },
    "remote_access_app": {
        "en": "Apps like AnyDesk let a stranger control your phone and bank apps.",
        "hi": "AnyDesk जैसे ऐप से अनजान व्यक्ति आपका फ़ोन और बैंक ऐप चला सकता है।",
        "mr": "AnyDesk सारख्या ॲपमुळे अनोळखी व्यक्ती तुमचा फोन आणि बँक ॲप वापरू शकते.",
    },
    "link_not_secure": {
        "en": "The link is not secure (http).",
        "hi": "लिंक सुरक्षित नहीं है (http)।",
        "mr": "लिंक सुरक्षित नाही (http).",
    },
    "link_shortened": {
        "en": "The link is shortened, which hides where it really goes.",
        "hi": "लिंक छोटा किया गया है, जिससे असली पता छिप जाता है।",
        "mr": "लिंक लहान केली आहे, त्यामुळे खरा पत्ता लपतो.",
    },
    "link_raw_ip": {
        "en": "The link uses a raw number address instead of a website name.",
        "hi": "लिंक में वेबसाइट के नाम की जगह सिर्फ़ नंबर वाला पता है।",
        "mr": "लिंकमध्ये वेबसाइटच्या नावाऐवजी फक्त आकड्यांचा पत्ता आहे.",
    },
    "link_lookalike_letters": {
        "en": "The link uses look-alike letters to copy a real website.",
        "hi": "लिंक में असली वेबसाइट जैसे दिखने वाले अक्षर हैं।",
        "mr": "लिंकमध्ये खऱ्या वेबसाइटसारखी दिसणारी अक्षरे वापरली आहेत.",
    },
    "link_risky_ending": {
        "en": "The website ending is often used by scam sites.",
        "hi": "इस वेबसाइट का अंत (जैसे .xyz) अक्सर धोखेबाज़ साइटों में दिखता है।",
        "mr": "या वेबसाइटचा शेवट (उदा. .xyz) फसव्या साइट्समध्ये नेहमी दिसतो.",
    },
    "link_hidden_target": {
        "en": "The link hides its real destination.",
        "hi": "लिंक अपना असली पता छिपा रहा है।",
        "mr": "लिंक आपला खरा पत्ता लपवत आहे.",
    },
    "link_fake_brand": {
        "en": "The link uses a bank or company name but is not their official website.",
        "hi": "लिंक में बैंक या कंपनी का नाम है, लेकिन यह उनकी असली वेबसाइट नहीं है।",
        "mr": "लिंकमध्ये बँकेचे किंवा कंपनीचे नाव आहे, पण ही त्यांची अधिकृत वेबसाइट नाही.",
    },
    "link_odd_name": {
        "en": "The website name looks random or unusual.",
        "hi": "वेबसाइट का नाम अजीब या बेतरतीब लगता है।",
        "mr": "वेबसाइटचे नाव विचित्र किंवा गोंधळलेले वाटते.",
    },
    "apk_download": {
        "en": "It asks you to install an APK file. These can take over your phone.",
        "hi": "इसमें APK फ़ाइल इंस्टॉल करने को कहा गया है। इससे फ़ोन पर कब्ज़ा हो सकता है।",
        "mr": "यात APK फाइल इन्स्टॉल करायला सांगितले आहे. त्यामुळे फोनचा ताबा जाऊ शकतो.",
    },
    "urgency": {
        "en": "It pressures you to act fast. Scammers don't want you to think.",
        "hi": "इसमें जल्दी करने का दबाव है। धोखेबाज़ नहीं चाहते कि आप सोचें।",
        "mr": "यात घाई करण्याचा दबाव आहे. फसवणारे तुम्हाला विचार करू देत नाहीत.",
    },
    "mobile_number_contact": {
        "en": "It asks you to contact a personal mobile number. Real companies use official helplines.",
        "hi": "इसमें निजी मोबाइल नंबर पर संपर्क करने को कहा गया है। असली कंपनियाँ आधिकारिक हेल्पलाइन देती हैं।",
        "mr": "यात खाजगी मोबाइल नंबरवर संपर्क करायला सांगितले आहे. खऱ्या कंपन्या अधिकृत हेल्पलाइन देतात.",
    },
    "money_request": {
        "en": "It asks for money or a payment.",
        "hi": "इसमें पैसे या भुगतान माँगा गया है।",
        "mr": "यात पैसे किंवा पेमेंट मागितले आहे.",
    },
    "ai_impersonation": {
        "en": "The sender pretends to be a bank, company, official or relative.",
        "hi": "भेजने वाला बैंक, कंपनी, अधिकारी या रिश्तेदार होने का नाटक कर रहा है।",
        "mr": "पाठवणारा बँक, कंपनी, अधिकारी किंवा नातेवाईक असल्याचे भासवत आहे.",
    },
    "ai_pressure_tactics": {
        "en": "It uses fear or pressure to rush you.",
        "hi": "इसमें डर या दबाव से जल्दबाज़ी करवाई जा रही है।",
        "mr": "यात भीती किंवा दबाव टाकून घाई करायला लावली आहे.",
    },
    "ai_too_good_to_be_true": {
        "en": "The offer is too good to be true.",
        "hi": "ऑफ़र इतना अच्छा है कि सच नहीं हो सकता।",
        "mr": "ऑफर इतकी चांगली आहे की ती खरी असू शकत नाही.",
    },
    "ai_asks_personal_info": {
        "en": "It asks for personal or bank details.",
        "hi": "इसमें निजी या बैंक की जानकारी माँगी गई है।",
        "mr": "यात वैयक्तिक किंवा बँकेची माहिती मागितली आहे.",
    },
    "ai_asks_payment": {
        "en": "It asks you to pay or transfer money.",
        "hi": "इसमें पैसे भरने या भेजने को कहा गया है।",
        "mr": "यात पैसे भरायला किंवा पाठवायला सांगितले आहे.",
    },
    "ai_unusual_sender": {
        "en": "The way it is written doesn't match a genuine sender.",
        "hi": "इसके लिखने का तरीका असली भेजने वाले जैसा नहीं है।",
        "mr": "याची लिहिण्याची पद्धत खऱ्या पाठवणाऱ्यासारखी नाही.",
    },
}

T = {
    "do_high": {
        "en": "What to do:\n• Don't click, call, pay or share any OTP/PIN\n• Block the sender\n• Lost money? Call 1930 at once or report on cybercrime.gov.in",
        "hi": "क्या करें:\n• क्लिक, कॉल, भुगतान न करें, OTP/PIN न बताएं\n• भेजने वाले को ब्लॉक करें\n• पैसे गए? तुरंत 1930 पर कॉल करें या cybercrime.gov.in पर शिकायत करें",
        "mr": "काय करावे:\n• क्लिक, फोन, पेमेंट करू नका, OTP/PIN सांगू नका\n• पाठवणाऱ्याला ब्लॉक करा\n• पैसे गेले? लगेच 1930 वर फोन करा किंवा cybercrime.gov.in वर तक्रार करा",
    },
    "do_medium": {
        "en": "What to do:\n• Don't act on it yet\n• Check directly with the bank or company using the number on their official website or card\n• Never share OTP or PIN",
        "hi": "क्या करें:\n• अभी कुछ न करें\n• बैंक या कंपनी से उनकी आधिकारिक वेबसाइट या कार्ड पर लिखे नंबर से खुद पुष्टि करें\n• OTP या PIN कभी न बताएं",
        "mr": "काय करावे:\n• आत्ता काहीही करू नका\n• बँक किंवा कंपनीकडे त्यांच्या अधिकृत वेबसाइट किंवा कार्डवरील नंबरवरून खात्री करा\n• OTP किंवा PIN कधीही सांगू नका",
    },
    "do_low": {
        "en": "This is not a guarantee. If anyone asks for money, OTP, PIN or an app install, stop and check first.",
        "hi": "यह गारंटी नहीं है। अगर कोई पैसे, OTP, PIN या ऐप इंस्टॉल माँगे, तो रुकें और पहले जाँच करें।",
        "mr": "ही खात्री नाही. कोणी पैसे, OTP, PIN किंवा ॲप इन्स्टॉल मागितल्यास थांबा आणि आधी तपासा.",
    },
    "type": {"en": "Type", "hi": "प्रकार", "mr": "प्रकार"},
    "why": {"en": "Why", "hi": "क्यों", "mr": "का"},
    "rules_only": {
        "en": "(Checked with our basic rules. Today's detailed checks are used up.)",
        "hi": "(बेसिक नियमों से जाँचा गया। आज की विस्तृत जाँचें खत्म हो गईं।)",
        "mr": "(मूलभूत नियमांनी तपासले. आजच्या सविस्तर तपासण्या संपल्या.)",
    },
    "welcome": {
        "en": "🙏 Namaste! I'm ScamSaathi.\n\nForward me any message, link or screenshot you're unsure about and I'll tell you if it looks like a scam.\n\nCommands:\n• FAMILY: protect your parents and get alerts\n• DASHBOARD: open your family dashboard\n• LANGUAGE: English / हिंदी / मराठी",
        "hi": "🙏 नमस्ते! मैं ScamSaathi हूँ।\n\nकोई भी संदिग्ध मैसेज, लिंक या स्क्रीनशॉट मुझे फ़ॉरवर्ड करें, मैं बताऊँगा कि यह धोखाधड़ी लगती है या नहीं।\n\nकमांड:\n• FAMILY: माता-पिता को सुरक्षित करें और अलर्ट पाएं\n• DASHBOARD: फ़ैमिली डैशबोर्ड खोलें\n• LANGUAGE: English / हिंदी / मराठी",
        "mr": "🙏 नमस्कार! मी ScamSaathi.\n\nकोणताही संशयास्पद मेसेज, लिंक किंवा स्क्रीनशॉट मला फॉरवर्ड करा, ती फसवणूक आहे का ते मी सांगेन.\n\nकमांड:\n• FAMILY: आई-वडिलांना सुरक्षित करा आणि अलर्ट मिळवा\n• DASHBOARD: फॅमिली डॅशबोर्ड उघडा\n• LANGUAGE: English / हिंदी / मराठी",
    },
    "family_start": {
        "en": "👨‍👩‍👧 Your family protection is ready.\n\nOpen your dashboard to add your parents:\n{link}\n\nThe link works once and expires in {minutes} minutes.",
        "hi": "👨‍👩‍👧 आपकी फ़ैमिली सुरक्षा तैयार है।\n\nमाता-पिता को जोड़ने के लिए डैशबोर्ड खोलें:\n{link}\n\nयह लिंक एक बार चलेगा और {minutes} मिनट में खत्म हो जाएगा।",
        "mr": "👨‍👩‍👧 तुमचे फॅमिली संरक्षण तयार आहे.\n\nआई-वडिलांना जोडण्यासाठी डॅशबोर्ड उघडा:\n{link}\n\nही लिंक एकदाच चालेल आणि {minutes} मिनिटांत बंद होईल.",
    },
    "dashboard_link": {
        "en": "🔐 Your dashboard login link:\n{link}\n\nIt works once and expires in {minutes} minutes. Don't share it.",
        "hi": "🔐 आपका डैशबोर्ड लॉगिन लिंक:\n{link}\n\nयह एक बार चलेगा और {minutes} मिनट में खत्म होगा। इसे किसी से शेयर न करें।",
        "mr": "🔐 तुमची डॅशबोर्ड लॉगिन लिंक:\n{link}\n\nही एकदाच चालेल आणि {minutes} मिनिटांत बंद होईल. कोणालाही पाठवू नका.",
    },
    "joined": {
        "en": "✅ You're now protected by {guardian}'s ScamSaathi family plan.\n\nWhen a message you forward looks dangerous, {guardian} gets an alert so they can call you. {share_note}\n\nTo stop sharing at any time, send STOP SHARING.",
        "hi": "✅ अब आप {guardian} के ScamSaathi फ़ैमिली प्लान से सुरक्षित हैं।\n\nजब आपका फ़ॉरवर्ड किया मैसेज खतरनाक लगेगा, {guardian} को अलर्ट जाएगा ताकि वे आपको फ़ोन कर सकें। {share_note}\n\nशेयरिंग बंद करने के लिए कभी भी STOP SHARING भेजें।",
        "mr": "✅ आता तुम्ही {guardian} यांच्या ScamSaathi फॅमिली प्लॅनने सुरक्षित आहात.\n\nतुम्ही फॉरवर्ड केलेला मेसेज धोकादायक वाटल्यास {guardian} यांना अलर्ट जाईल, म्हणजे ते तुम्हाला फोन करू शकतील. {share_note}\n\nशेअरिंग थांबवण्यासाठी कधीही STOP SHARING पाठवा.",
    },
    "share_verdict_only": {
        "en": "They see only the result, not your message.",
        "hi": "उन्हें सिर्फ़ नतीजा दिखेगा, आपका मैसेज नहीं।",
        "mr": "त्यांना फक्त निकाल दिसेल, तुमचा मेसेज नाही.",
    },
    "share_on": {
        "en": "Your family can now see a short, masked copy of messages you check. Send HIDE MESSAGES to turn this off.",
        "hi": "अब आपका परिवार आपके जाँचे गए मैसेज की छोटी, छिपाई हुई कॉपी देख सकता है। बंद करने के लिए HIDE MESSAGES भेजें।",
        "mr": "आता तुमचे कुटुंब तुम्ही तपासलेल्या मेसेजची छोटी, लपवलेली प्रत पाहू शकते. बंद करण्यासाठी HIDE MESSAGES पाठवा.",
    },
    "share_off": {
        "en": "Your family now sees only the result, not your messages.",
        "hi": "अब आपके परिवार को सिर्फ़ नतीजा दिखेगा, आपके मैसेज नहीं।",
        "mr": "आता तुमच्या कुटुंबाला फक्त निकाल दिसेल, तुमचे मेसेज नाहीत.",
    },
    "join_failed": {
        "en": "That family code is wrong or has expired. Ask your family member to send a new one.",
        "hi": "यह फ़ैमिली कोड गलत है या खत्म हो गया है। परिवार के सदस्य से नया कोड माँगें।",
        "mr": "हा फॅमिली कोड चुकीचा आहे किंवा संपला आहे. कुटुंबातील व्यक्तीकडून नवीन कोड मागा.",
    },
    "join_self": {
        "en": "That's your own family code. Send it to your parent so they can join from their phone.",
        "hi": "यह आपका अपना फ़ैमिली कोड है। इसे अपने माता-पिता को भेजें ताकि वे अपने फ़ोन से जुड़ सकें।",
        "mr": "हा तुमचाच फॅमिली कोड आहे. तो आई-वडिलांना पाठवा, म्हणजे ते त्यांच्या फोनवरून जोडले जातील.",
    },
    "left": {
        "en": "You've stopped sharing with your family. You can still forward messages to check them.",
        "hi": "आपने परिवार के साथ शेयरिंग बंद कर दी है। आप अब भी मैसेज जाँच के लिए भेज सकते हैं।",
        "mr": "तुम्ही कुटुंबासोबत शेअरिंग थांबवले आहे. तुम्ही अजूनही मेसेज तपासण्यासाठी पाठवू शकता.",
    },
    "language_set": {"en": "Language set to English.", "hi": "भाषा हिंदी कर दी गई है।", "mr": "भाषा मराठी केली आहे."},
    "language_menu": {
        "en": "Reply with ENGLISH, HINDI or MARATHI.",
        "hi": "ENGLISH, HINDI या MARATHI लिखकर भेजें।",
        "mr": "ENGLISH, HINDI किंवा MARATHI असे लिहून पाठवा.",
    },
    "image_no_ai": {
        "en": "I couldn't read this image right now. Please copy and paste the message text instead.",
        "hi": "अभी मैं यह फ़ोटो नहीं पढ़ पाया। कृपया मैसेज का टेक्स्ट कॉपी करके भेजें।",
        "mr": "आत्ता मी हा फोटो वाचू शकलो नाही. कृपया मेसेजचा मजकूर कॉपी करून पाठवा.",
    },
    "unsupported": {
        "en": "I can check text messages, links and screenshots. Please forward one of those.",
        "hi": "मैं टेक्स्ट मैसेज, लिंक और स्क्रीनशॉट जाँच सकता हूँ। इनमें से कोई एक भेजें।",
        "mr": "मी टेक्स्ट मेसेज, लिंक आणि स्क्रीनशॉट तपासू शकतो. यापैकी एक पाठवा.",
    },
    "guardian_alert": {
        "en": "🚨 ScamSaathi alert\n{member} just received a {risk} message: {category}.\n\nPlease call them before they reply, click or pay.\nDetails: {link}",
        "hi": "🚨 ScamSaathi अलर्ट\n{member} को अभी एक {risk} मैसेज मिला: {category}।\n\nजवाब, क्लिक या भुगतान से पहले उन्हें फ़ोन करें।\nविवरण: {link}",
        "mr": "🚨 ScamSaathi अलर्ट\n{member} यांना आत्ता एक {risk} मेसेज आला: {category}.\n\nते उत्तर, क्लिक किंवा पेमेंट करण्याआधी त्यांना फोन करा.\nतपशील: {link}",
    },
    "risk_word_high": {"en": "high-risk", "hi": "बहुत खतरनाक", "mr": "जास्त धोकादायक"},
    "risk_word_medium": {"en": "suspicious", "hi": "संदिग्ध", "mr": "संशयास्पद"},
}


def t(key: str, lang: str, **kw) -> str:
    entry = T[key]
    text = entry.get(lang) or entry["en"]
    return text.format(**kw) if kw else text


def label(table: dict, key: str, lang: str) -> str:
    entry = table.get(key) or {}
    return entry.get(lang) or entry.get("en") or key


def verdict_reply(v: Verdict, lang: str, rules_only_note: bool = False) -> str:
    lines = [label(RISK_LABEL, v.risk, lang)]
    if v.category != "unknown":
        lines.append(f"{t('type', lang)}: {label(CATEGORY, v.category, lang)}")
    reasons = [label(REASON, r, lang) for r in v.reasons if r in REASON][:3]
    if reasons:
        lines.append("")
        lines.append(f"{t('why', lang)}:")
        lines.extend(f"• {r}" for r in reasons)
    lines.append("")
    lines.append(t(f"do_{v.risk}", lang))
    if rules_only_note:
        lines.append("")
        lines.append(t("rules_only", lang))
    return "\n".join(lines)
