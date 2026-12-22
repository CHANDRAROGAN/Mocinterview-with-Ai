# Tamil versions of the offline questions (technical terms stay in English)
TA = {
 "Project / Lab": "உங்கள் project அல்லது lab ஒன்றை விளக்குங்கள். நீங்கள் என்ன செய்தீர்கள், என்ன பிரச்சனை வந்தது, எப்படி சரி செய்தீர்கள்?",
 "TCP/IP": "IP ping ஆகிறது, ஆனால் TCP application connect ஆகவில்லை. எப்படி சரிபார்ப்பீர்கள்?",
 "OSI Model": "Internet வேலை செய்யவில்லை. OSI layer வாரியாக எப்படி சோதிப்பீர்கள்?",
 "DNS": "IP மூலம் website திறக்கிறது, பெயர் மூலம் திறக்கவில்லை. என்ன சோதிப்பீர்கள்?",
 "DHCP": "PC-க்கு 169.254 address கிடைக்கிறது. ஏன்? எப்படி சரி செய்வீர்கள்?",
 "Subnetting": "192.168.10.0/24 network-ஐ நான்கு சம subnet-களாக பிரியுங்கள். Mask, range, host எண்ணிக்கை சொல்லுங்கள்.",
 "VLAN": "வெவ்வேறு VLAN-களில் உள்ள இரண்டு PC-கள் பேச எப்படி அமைப்பீர்கள்?",
 "Routing": "இரண்டு router-களில் உள்ள LAN-கள் இணையவில்லை. என்ன configure செய்து சோதிப்பீர்கள்?",
 "Switching": "Switch எப்படி MAC address கற்றுக்கொள்கிறது? பழுதான port-ஐ எப்படி கண்டுபிடிப்பீர்கள்?",
 "Firewall": "Web வேலை செய்கிறது, SSH தடுக்கப்படுகிறது. பாதுகாப்பாக எப்படி சரி செய்வீர்கள்?",
 "Cisco Packet Tracer": "Packet Tracer-ல் இரண்டு VLAN network-ஐ எப்படி உருவாக்கி சோதிப்பீர்கள்?",
 "Linux Networking": "Linux server gateway-ஐ அடையவில்லை. எந்த command-களை பயன்படுத்துவீர்கள்?",
 "Python": "Order மாறாமல் list-ல் உள்ள duplicate-களை எப்படி நீக்குவீர்கள்?",
 "C": "C-ல் memory leak என்றால் என்ன? எப்படி தவிர்ப்பீர்கள்?",
 "C++": "C++-ல் constructor, destructor எப்படி resource-களை கையாள உதவுகின்றன?",
 "Java": "Method overloading, overriding வித்தியாசத்தை உதாரணத்துடன் சொல்லுங்கள்.",
 "HTML": "அனைவரும் பயன்படுத்தக்கூடிய login form-ஐ எப்படி உருவாக்குவீர்கள்?",
 "CSS": "Mobile screen-ல் page உடைகிறது. எப்படி கண்டுபிடித்து சரி செய்வீர்கள்?",
 "JavaScript": "Button click செய்தால் எதுவும் நடக்கவில்லை. எப்படி debug செய்வீர்கள்?",
 "Flask": "Flask route 500 error தருகிறது. எப்படி கண்டுபிடித்து சரி செய்வீர்கள்?",
 "SQL": "Users table-ல் duplicate email-களை எப்படி கண்டுபிடிப்பீர்கள்?",
 "MySQL": "MySQL query மெதுவாக உள்ளது. என்ன செய்வீர்கள்?",
 "SQLite": "User input-ஐ Python மூலம் SQLite-ல் பாதுகாப்பாக எப்படி சேர்ப்பீர்கள்?",
 "Git": "நீங்களும் நண்பரும் ஒரே வரிகளை மாற்றினீர்கள். Conflict-ஐ எப்படி தீர்ப்பீர்கள்?",
 "REST API": "Student record-களுக்கு REST endpoint-களை எப்படி வடிவமைப்பீர்கள்?",
}
FALLBACK = "உங்கள் திறமை சார்ந்த ஒரு பிரச்சனையை சொல்லி, அதை எப்படி கண்டுபிடித்து சரி செய்வீர்கள் என்று விளக்குங்கள்."


def tamil(question):
    return question.get("question_ta") or TA.get(question.get("category"), FALLBACK)
