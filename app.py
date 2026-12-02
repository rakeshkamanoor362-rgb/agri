import re
import uuid
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# =====================================================================
# STATE COORDINATES
# =====================================================================
STATE_COORDS = {
    "Punjab": [30.73, 76.78], "Haryana": [29.06, 76.09], "Delhi": [28.61, 77.21],
    "Uttar Pradesh": [26.85, 80.95], "Bihar": [25.60, 85.14], "Maharashtra": [19.75, 75.71],
    "Karnataka": [12.97, 77.59], "Tamil Nadu": [11.13, 78.66], "Telangana": [17.12, 79.21],
    "Rajasthan": [26.91, 75.78], "Gujarat": [23.21, 72.63], "Madhya Pradesh": [23.25, 77.41]
}

# =====================================================================
# REAL LIFE PHOTOGRAPHY CDN (Verified high-resolution real photos)
# =====================================================================
P = {
    "tractor":    "https://images.pexels.com/photos/19192267/pexels-photo-19192267.jpeg?auto=compress&cs=tinysrgb&w=800",
    "harvester":  "https://images.pexels.com/photos/27037415/pexels-photo-27037415.jpeg?auto=compress&cs=tinysrgb&w=800",
    "rotavator":  "https://images.pexels.com/photos/5454206/pexels-photo-5454206.jpeg?auto=compress&cs=tinysrgb&w=800",
    "drone":      "https://images.pexels.com/photos/34182315/pexels-photo-34182315.jpeg?auto=compress&cs=tinysrgb&w=800",
    "seeder":     "https://images.pexels.com/photos/34632627/pexels-photo-34632627.jpeg?auto=compress&cs=tinysrgb&w=800",
    "potato":     "https://images.pexels.com/photos/27054126/pexels-photo-27054126.jpeg?auto=compress&cs=tinysrgb&w=800",
    "rice":       "https://images.pexels.com/photos/36346840/pexels-photo-36346840.jpeg?auto=compress&cs=tinysrgb&w=800",
    "tomatoes":   "https://images.pexels.com/photos/533280/pexels-photo-533280.jpeg?auto=compress&cs=tinysrgb&w=800",
    "mustard":    "https://images.pexels.com/photos/30027910/pexels-photo-30027910.jpeg?auto=compress&cs=tinysrgb&w=800",
    "spinach":    "https://images.pexels.com/photos/2325843/pexels-photo-2325843.jpeg?auto=compress&cs=tinysrgb&w=800",
    "mangoes":    "https://images.pexels.com/photos/918643/pexels-photo-918643.jpeg?auto=compress&cs=tinysrgb&w=800",
    "cotton":     "https://images.pexels.com/photos/4264828/pexels-photo-4264828.jpeg?auto=compress&cs=tinysrgb&w=800",
    "truck_ref":  "https://images.pexels.com/photos/40123480/pexels-photo-40123480.jpeg?auto=compress&cs=tinysrgb&w=800",
    "truck_flat": "https://images.pexels.com/photos/2199293/pexels-photo-2199293.jpeg?auto=compress&cs=tinysrgb&w=800",
    "truck_mini": "https://images.pexels.com/photos/7873720/pexels-photo-7873720.jpeg?auto=compress&cs=tinysrgb&w=800",
    "labor_crew": "https://images.pexels.com/photos/9798988/pexels-photo-9798988.jpeg?auto=compress&cs=tinysrgb&w=800",
    "labor_wheat":"https://images.pexels.com/photos/30269788/pexels-photo-30269788.jpeg?auto=compress&cs=tinysrgb&w=800",
    "labor_fruit":"https://images.pexels.com/photos/6877065/pexels-photo-6877065.jpeg?auto=compress&cs=tinysrgb&w=800",
    "u_farmer":   "https://images.pexels.com/photos/2382325/pexels-photo-2382325.jpeg?auto=compress&cs=tinysrgb&w=120",
    "u_buyer":    "https://images.pexels.com/photos/774909/pexels-photo-774909.jpeg?auto=compress&cs=tinysrgb&w=120",
    "u_owner":    "https://images.pexels.com/photos/1222271/pexels-photo-1222271.jpeg?auto=compress&cs=tinysrgb&w=120",
    "u_trans":    "https://images.pexels.com/photos/837358/pexels-photo-837358.jpeg?auto=compress&cs=tinysrgb&w=120",
    "u_admin":    "https://images.pexels.com/photos/2379004/pexels-photo-2379004.jpeg?auto=compress&cs=tinysrgb&w=120",
    "hero_field": "https://images.pexels.com/photos/440731/pexels-photo-440731.jpeg?auto=compress&cs=tinysrgb&w=1600",
    "weather_sky":"https://images.pexels.com/photos/209831/pexels-photo-209831.jpeg?auto=compress&cs=tinysrgb&w=400",
    "comm_talk":  "https://images.pexels.com/photos/1181355/pexels-photo-1181355.jpeg?auto=compress&cs=tinysrgb&w=400",
}

users_db = {
    "farmer1": {"password": "pass123", "role": "farmer", "name": "Ramesh Kumar", "phone": "+91 98765 43210",
                "village": "Khanna", "district": "Ludhiana", "state": "Punjab", "lat": 30.7046, "lng": 76.2190,
                "avatar": P["u_farmer"], "verified": True, "rating": 4.8},
    "buyer1": {"password": "pass123", "role": "buyer", "name": "Priya Exports", "phone": "+91 98111 22334",
               "village": "Chandni Chowk", "district": "Delhi", "state": "Delhi", "lat": 28.6506, "lng": 77.2303,
               "avatar": P["u_buyer"], "verified": True, "rating": 4.6},
    "owner1": {"password": "pass123", "role": "equipment_owner", "name": "Singh Tractors", "phone": "+91 97270 55612",
               "village": "Karnal Road", "district": "Karnal", "state": "Haryana", "lat": 29.6857, "lng": 76.9905,
               "avatar": P["u_owner"], "verified": True, "rating": 4.9},
    "transport1": {"password": "pass123", "role": "transport", "name": "FastCrop Logistics", "phone": "+91 99100 45678",
                   "village": "Mathura Road", "district": "Agra", "state": "Uttar Pradesh", "lat": 27.1767, "lng": 78.0081,
                   "avatar": P["u_trans"], "verified": True, "rating": 4.7},
    "admin": {"password": "admin123", "role": "admin", "name": "AgroLink Admin", "phone": "+91 11000 00000",
              "village": "HQ", "district": "New Delhi", "state": "Delhi", "lat": 28.6139, "lng": 77.2090,
              "avatar": P["u_admin"], "verified": True, "rating": 5.0},
}

equipment_db = [
    {"id": "eq1", "name": "John Deere 5050D Tractor", "category": "tractor", "price": 1200, "unit": "day",
     "location": "Ludhiana, Punjab", "owner": "owner1", "owner_name": "Singh Tractors", "rating": 4.9, "reviews": 42,
     "photo": P["tractor"], "available": True, "hp": 50, "year": 2022, "description": "Well-maintained John Deere 5050D tractor for tillage, sowing, and heavy field transport."},
    {"id": "eq2", "name": "CLAAS Lexion Harvester", "category": "harvester", "price": 3500, "unit": "day",
     "location": "Karnal, Haryana", "owner": "owner1", "owner_name": "Singh Tractors", "rating": 4.7, "reviews": 28,
     "photo": P["harvester"], "available": True, "hp": 320, "year": 2021, "description": "High-efficiency combine harvester for wheat, paddy, and corn. Covers 15 acres/day."},
    {"id": "eq3", "name": "Rotavator 7ft Heavy Duty", "category": "rotavator", "price": 800, "unit": "day",
     "location": "Amritsar, Punjab", "owner": "farmer1", "owner_name": "Ramesh Kumar", "rating": 4.5, "reviews": 15,
     "photo": P["rotavator"], "available": True, "hp": 0, "year": 2023, "description": "Heavy-duty rotavator with boron steel blades for smooth seedbed preparation."},
    {"id": "eq4", "name": "Agricultural Drone DJI Agras", "category": "drone", "price": 2000, "unit": "day",
     "location": "Hisar, Haryana", "owner": "owner1", "owner_name": "Singh Tractors", "rating": 4.8, "reviews": 33,
     "photo": P["drone"], "available": True, "hp": 0, "year": 2023, "description": "Precision crop spraying drone. Covers 40 acres/day with RTK accuracy and 40% pesticide savings."},
    {"id": "eq5", "name": "Paddy Seeder 8-row", "category": "seeder", "price": 600, "unit": "day",
     "location": "Patiala, Punjab", "owner": "farmer1", "owner_name": "Ramesh Kumar", "rating": 4.6, "reviews": 19,
     "photo": P["seeder"], "available": False, "hp": 0, "year": 2022, "description": "8-row direct paddy seeder with precise row spacing and depth control."},
    {"id": "eq6", "name": "Potato Digger Machine", "category": "other", "price": 950, "unit": "day",
     "location": "Agra, Uttar Pradesh", "owner": "owner1", "owner_name": "Singh Tractors", "rating": 4.4, "reviews": 11,
     "photo": P["potato"], "available": True, "hp": 65, "year": 2020, "description": "Efficient vibrating potato harvester. Gently digs tubers without skin damage."},
]

EQ_NAMES = {
    "eq1": {"hi": "जॉन डीयर 5050D ट्रैक्टर", "kn": "ಜಾನ್ ಡೀರ್ 5050D ಟ್ರ್ಯಾಕ್ಟರ್", "ta": "ஜான் டீர் 5050D டிராக்டர்", "te": "జాన్ డీర్ 5050D ట్రాక్టర్", "pa": "ਜੌਨ ਡੀਅਰ 5050D ਟਰੈਕਟਰ"},
    "eq2": {"hi": "क्लास लेक्सियन हार्वेस्टर", "kn": "ಕ್ಲಾಸ್ ಲೆಕ್ಸಿಯಾನ್ ಹಾರ್ವೆಸ್ಟರ್", "ta": "கிளாஸ் லெக்சியன் அறுவடை இயந்திரம்", "te": "క్లాస్ లెక్సియాన్ హార్వెస్టర్", "pa": "ਕਲਾਸ ਲੈਕਸੀਅਨ ਹਾਰਵੈਸਟਰ"},
    "eq3": {"hi": "रोटावेटर 7 फुट हैवी ड्यूटी", "kn": "ರೋಟಾವೇಟರ್ 7 ಅಡಿ ಹೆವಿ ಡ್ಯೂಟಿ", "ta": "ரோட்டாவேட்டர் 7 அடி", "te": "రోటావేటర్ 7 అడుగులు", "pa": "ਰੋਟਾਵੇਟਰ 7 ਫੁੱਟ"},
    "eq4": {"hi": "कृषि ड्रोन डीजेआई अग्रास", "kn": "ಕೃಷಿ ಡ್ರೋನ್ ಡಿಜೆಐ ಅಗ್ರಾಸ್", "ta": "வேளாண் ட்ரோன் டிஜேஐ அக்ராஸ்", "te": "వ్యవసాయ డ్రోన్ డీజేఐ ఆగ్రాస్", "pa": "ਖੇਤੀਬਾੜੀ ਡਰੋਨ ਡੀਜੇਆਈ ਐਗਰਾਸ"},
    "eq5": {"hi": "धान बिजाई मशीन 8-पंक्ति", "kn": "ಭತ್ತ ಬಿತ್ತನೆ ಯಂತ್ರ 8-ಸಾಲು", "ta": "நெல் விதைப்பான் 8-வரிசை", "te": "వరి విత్తనాల యంత్రం 8-వరుసలు", "pa": "ਝੋਨਾ ਬਿਜਾਈ ਮਸ਼ੀਨ 8-ਕਤਾਰ"},
    "eq6": {"hi": "आलू खुदाई मशीन", "kn": "ಆಲೂಗಡ್ಡೆ ಅಗೆಯುವ ಯಂತ್ರ", "ta": "உருளைக்கிழங்கு தோண்டும் இயந்திரம்", "te": "బంగాళాదుంప తవ్వే యంత్రం", "pa": "ਆਲੂ ਪੁੱਟਣ ਵਾਲੀ ਮਸ਼ੀਨ"},
}
for e in equipment_db:
    e["name_i18n"] = EQ_NAMES.get(e["id"], {})

crops_db = [
    {"id": "cr1", "name": "Premium Basmati Rice", "category": "grains", "price": 45, "unit": "kg", "quantity": 5000,
     "location": "Karnal, Haryana", "farmer": "farmer1", "farmer_name": "Ramesh Kumar", "rating": 4.8, "freshness": "Fresh",
     "photo": P["rice"], "description": "Grade-A 1121 aromatic Basmati Rice with extra long grain. Direct from farm.", "emergency": False, "verified": True,
     "name_i18n": {"hi": "प्रीमियम बासमती चावल", "kn": "ಪ್ರೀಮಿಯಂ ಬಾಸ್ಮತಿ ಅಕ್ಕಿ", "ta": "பிரீமியம் பாசுமதி அரிசி", "te": "ప్రీమియం బాస్మతి బియ్యం", "pa": "ਪ੍ਰੀਮੀਅਮ ਬਾਸమਤੀ ਚੌਲ"}},
    {"id": "cr2", "name": "Organic Tomatoes", "category": "vegetables", "price": 25, "unit": "kg", "quantity": 800,
     "location": "Nashik, Maharashtra", "farmer": "farmer1", "farmer_name": "Ramesh Kumar", "rating": 4.6, "freshness": "Fresh",
     "photo": P["tomatoes"], "description": "Pesticide-free red farm tomatoes. Harvested within 24 hours, firm and juicy.", "emergency": True, "verified": True,
     "name_i18n": {"hi": "जैविक लाल टमाटर", "kn": "ಸಾವಯವ ಟೊಮೇಟೊ", "ta": "இயற்கை தக்காளி", "te": "సేంద్రీయ టమాటాలు", "pa": "ਜੈਵਿਕ ਟਮਾਟਰ"}},
    {"id": "cr3", "name": "Yellow Mustard Seeds", "category": "oilseeds", "price": 58, "unit": "kg", "quantity": 3000,
     "location": "Bharatpur, Rajasthan", "farmer": "farmer1", "farmer_name": "Ramesh Kumar", "rating": 4.7, "freshness": "Dried",
     "photo": P["mustard"], "description": "High oil content sun-dried mustard seeds. Ideal for cold-pressed oil extraction.", "emergency": False, "verified": True,
     "name_i18n": {"hi": "पीली सरसों के बीज", "kn": "ಹಳದಿ ಸಾಸಿವೆ ಬೀಜಗಳು", "ta": "மஞ்சள் கடுகு விதைகள்", "te": "పసుపు ఆవాలు", "pa": "ਪੀਲੀ ਸਰ੍ਹੋਂ ਦੇ ਬੀਜ"}},
    {"id": "cr4", "name": "Fresh Spinach", "category": "vegetables", "price": 18, "unit": "kg", "quantity": 200,
     "location": "Delhi NCR", "farmer": "farmer1", "farmer_name": "Ramesh Kumar", "rating": 4.5, "freshness": "Very Fresh",
     "photo": P["spinach"], "description": "Morning harvest crisp green spinach. Urgent dispatch to retain freshness.", "emergency": True, "verified": False,
     "name_i18n": {"hi": "ताज़ा हरा पालक", "kn": "ತಾಜಾ ಪಾಲಕ್ ಸೊಪ್ಪು", "ta": "புதிய பசலைக் கீரை", "te": "తాజా పాలకూర", "pa": "ਤਾਜ਼ਾ ਹਰਾ ਪਾਲਕ"}},
    {"id": "cr5", "name": "Alphonso Mangoes", "category": "fruits", "price": 180, "unit": "kg", "quantity": 500,
     "location": "Ratnagiri, Maharashtra", "farmer": "farmer1", "farmer_name": "Ramesh Kumar", "rating": 4.9, "freshness": "Fresh",
     "photo": P["mangoes"], "description": "GI-tagged Ratnagiri Alphonso (Hapus) mangoes. Export quality naturally ripened.", "emergency": False, "verified": True,
     "name_i18n": {"hi": "रत्नागिरी अलफांसो आम", "kn": "ಆಲ್ಫೋನ್ಸೋ ಮಾವಿನಹಣ್ಣು", "ta": "ரத்னகிரி அல்போன்சா மாம்பழம்", "te": "రత్నగిరి అల్ఫోన్సో మామిడి", "pa": "ਅਲਫਾਂਸੋ ਅੰਬ"}},
    {"id": "cr6", "name": "Raw Cotton Bales", "category": "fiber", "price": 65, "unit": "kg", "quantity": 10000,
     "location": "Vidarbha, Maharashtra", "farmer": "farmer1", "farmer_name": "Ramesh Kumar", "rating": 4.3, "freshness": "Dried",
     "photo": P["cotton"], "description": "Long-staple raw cotton bolls. Uniform moisture content, ready for textile ginning.", "emergency": False, "verified": True,
     "name_i18n": {"hi": "कच्ची कपास की गांठें", "kn": "ಕಚ್ಚಾ ಹತ್ತಿ ಗಂಟುಗಳು", "ta": "மூல பருத்தி கட்டுகள்", "te": "ముడి పత్తి బేళ్ళు", "pa": "ਕੱਚੀ ਕਪਾਹ ਦੀਆਂ ਗੰਢਾਂ"}},
]

posts_db = [
    {"id": "p1", "author": "farmer1", "author_name": "Ramesh Kumar", "avatar": P["u_farmer"],
     "title": "Best practices for wheat sowing in November",
     "content": "For this Rabi season: maintain soil pH 6.5-7.5. Use certified HD-2967 seeds and give first irrigation at crown root initiation stage (21 days) for optimal tillering.",
     "likes": 47, "comments": [{"author": "Priya Exports", "text": "Solid advice! Clean grains command top mandi rates."},
                                {"author": "Singh Tractors", "text": "Deep rotavator tillage 10 days before sowing gives best root aeration."}],
     "tags": ["wheat", "rabi", "Punjab"], "time": "5h ago"},
    {"id": "p2", "author": "owner1", "author_name": "Singh Tractors", "avatar": P["u_owner"],
     "title": "Drone spraying vs conventional tractor spraying trial",
     "content": "Drone pesticide spraying over 120 acres reduced chemical use by 38%, water usage by 85%, and covered 40 acres in under 4 hours.",
     "likes": 89, "comments": [{"author": "Ramesh Kumar", "text": "Saved 3 days of manual labor on my cotton field."}],
     "tags": ["drone", "smart-farming"], "time": "1d ago"},
]

transport_db = [
    {"id": "tr1", "name": "FastCrop Refrigerated Express", "type": "refrigerated", "capacity": "10 tons", "price": 2500, "unit": "trip",
     "location": "Delhi NCR Hub", "owner": "transport1", "rating": 4.8, "reviews": 67, "available": True, "photo": P["truck_ref"],
     "description": "Temperature-controlled reefer container truck for perishables like tomatoes, milk and fruits. Real-time GPS tracked."},
    {"id": "tr2", "name": "KisanTransport Pro Freight", "type": "flatbed", "capacity": "20 tons", "price": 1800, "unit": "trip",
     "location": "Punjab Hub", "owner": "transport1", "rating": 4.6, "reviews": 43, "available": True, "photo": P["truck_flat"],
     "description": "Heavy commercial multi-axle freight truck with waterproof tarpaulins for bulk grain, seed, and fertilizer transport."},
    {"id": "tr3", "name": "SpeedyHarvest Farm Pickup", "type": "mini-truck", "capacity": "2 tons", "price": 800, "unit": "trip",
     "location": "Local Hub (50km radius)", "owner": "transport1", "rating": 4.5, "reviews": 28, "available": False, "photo": P["truck_mini"],
     "description": "Compact utility pickup for rapid farm-to-mandi delivery. Same-day service with fast loading and unloading."},
]

labor_db = [
    {"id": "lb1", "name": "Rajendra & Field Crew", "skills": ["Harvesting", "Planting", "Irrigation"], "workers": 8, "daily_rate": 450,
     "location": "Muzaffarpur, Bihar", "rating": 4.7, "reviews": 34, "available": True, "photo": P["labor_crew"],
     "description": "Experienced agricultural team specializing in paddy transplanting, weeding, and vegetable harvesting."},
    {"id": "lb2", "name": "Punjab Skilled Harvesting Team", "skills": ["Wheat Harvesting", "Combine Assistance", "Tractor Operation"], "workers": 15, "daily_rate": 500,
     "location": "Jalandhar, Punjab", "rating": 4.8, "reviews": 52, "available": True, "photo": P["labor_wheat"],
     "description": "Mechanized farm crew trained in grain harvesting, thresher operation, and bagging."},
    {"id": "lb3", "name": "Horticulture & Orchard Specialists", "skills": ["Fruit Plucking", "Quality Grading", "Export Packing"], "workers": 6, "daily_rate": 550,
     "location": "Ratnagiri, Maharashtra", "rating": 4.9, "reviews": 29, "available": True, "photo": P["labor_fruit"],
     "description": "Expert fruit harvesting specialists. Trained in delicate fruit picking without bruising or damage."},
]

bookings_db = []

# =====================================================================
# TRANSLATIONS
# =====================================================================
T = {
"en": {
  "tagline": "Connecting Agriculture", "nav_home": "Home", "nav_equipment": "Equipment", "nav_market": "Market",
  "nav_transport": "Transport", "nav_labor": "Labor", "nav_weather": "Weather", "nav_forum": "Forum", "nav_chat": "Chat",
  "login": "Sign In", "logout": "Sign Out", "profile": "Profile", "day": "Day", "night": "Night", "notifications": "Notifications",
  "hero_badge": "India's Unified Agriculture Platform", "hero_t1": "Grow More,", "hero_t2": "Earn More", "hero_t3": "with",
  "hero_sub": "Connect farmers, buyers, equipment owners, transporters and skilled workers on one verified platform.",
  "get_started": "Get Started", "browse_market": "Browse Market",
  "c_rent": "Rent Equipment", "c_rent_s": "Tractors, harvesters & drones", "c_sell": "Sell Crops", "c_sell_s": "Direct mandi & buyer sales",
  "c_transport": "Book Transport", "c_transport_s": "Refrigerated & bulk logistics", "c_labor": "Hire Labor", "c_labor_s": "Verified agricultural workers",
  "c_weather": "Weather & Mandi", "c_weather_s": "Live forecasts & mandi prices", "c_comm": "Community", "c_comm_s": "Expert farmer discussions",
  "s_farmers": "Active Farmers", "s_equip": "Machinery Listed", "s_trans": "Trading Volume", "s_states": "States Connected",
  "eq_title": "Equipment Rental", "eq_sub": "Rent tractors, combine harvesters, rotavators and drones near you",
  "list_equipment": "+ List Equipment", "search_equipment": "Search equipment by name or location...",
  "all_cat": "All Categories", "cat_tractor": "Tractors", "cat_harvester": "Combine Harvesters", "cat_drone": "Spraying Drones",
  "cat_seeder": "Seeders & Planters", "cat_rotavator": "Rotavators", "cat_other": "Specialized Implements",
  "all_status": "All Availability", "available": "Available", "booked": "Booked",
  "mk_title": "Crop Marketplace", "mk_sub": "Direct farm-gate trade between growers and verified wholesale buyers",
  "list_crop": "+ List Crop", "em_title": "Emergency Perishable Crop Sales", "em_sub": "Immediate dispatch required for farm-fresh produce to prevent post-harvest loss.",
  "view_all": "View All", "all_crops": "All Farm Listings", "search_crops": "Search crops by name, category or region...",
  "cat_grains": "Grains & Cereals", "cat_veg": "Vegetables", "cat_fruit": "Fruits", "cat_oilseed": "Oilseeds", "cat_fiber": "Fiber Crops",
  "urgent_sale": "URGENT SALE", "buy_now": "Buy Now", "unavailable": "Currently Unavailable", "book_now": "Book Now", "verified": "Verified Grower",
  "tr_title": "Transport & Freight Booking", "tr_sub": "Reliable farm-to-mandi and inter-state agricultural freight logistics",
  "list_vehicle": "+ List Vehicle", "busy": "Engaged", "book": "Book Transport",
  "lb_title": "Agricultural Labor Hiring", "lb_sub": "Hire skilled teams for sowing, intercultural operations, and harvesting",
  "list_worker": "+ Register as Worker", "hired": "Engaged", "hire": "Hire Team", "workers": "workers", "per_worker_day": "/ worker / day",
  "wx_title": "Weather & Live Mandi Rates", "wx_sub": "Real-time meteorological insights and official APMC market rates",
  "mandi_title": "Mandi Market Prices", "mandi_sub": "Daily arrival and modal prices across agricultural markets",
  "sample_mandi": "Real-time APMC Mandi price feed", "th_crop": "Crop Commodity", "th_mandi": "Mandi",
  "th_price": "Price (INR/Qtl)", "th_change": "Daily Trend", "th_msp": "Govt. MSP", "na": "N/A",
  "fo_title": "Farmer Advisory Community", "fo_sub": "Ask questions, share agronomic insights, and learn from progressive farmers",
  "new_post": "Create Post", "comments": "Comments", "write_comment": "Write a helpful reply...", "post": "Post",
  "post_liked": "Post upvoted", "comment_added": "Comment posted successfully", "conversations": "Direct Messages", "select_conv": "Select a conversation",
  "online": "Active", "start_conv": "Start a Conversation", "start_conv_sub": "Select any grower or trader to message", "type_msg": "Type your message...",
  "select_first": "Please select a conversation first", "welcome_back": "Welcome to AgroLink",
  "signin_sub": "Sign in with your mobile number or username to access all features",
  "demo_accounts": "Click a demo account for instant access:", "password": "Password", "phone": "Mobile Number",
  "enter_pass": "Enter password", "sign_in": "Sign In", "no_account": "New to AgroLink?", "create_one": "Create an account",
  "join_title": "Join AgroLink", "join_sub": "Register your farm or business in seconds", "full_name": "Full Name", "state": "State",
  "create_pass": "Create Password", "i_am": "Select your primary role:", "r_farmer": "Farmer / Producer", "r_buyer": "Wholesale Buyer / Trader",
  "r_equip": "Equipment Owner", "r_transport": "Transport Provider", "create_account": "Complete Registration", "have_account": "Already registered?",
  "sign_in_link": "Sign in here", "fill_all": "Please fill in all required fields", "invalid_creds": "Invalid credentials. Please verify and retry.",
  "no_account_found": "No account found with this identifier. Please register.", "already_registered": "This mobile number is already registered. Please sign in.",
  "bad_phone": "Please enter a valid 10-digit Indian mobile number", "welcome_new": "Welcome to AgroLink", "welcome_name": "Welcome back",
  "logged_out": "Signed out successfully", "login_required": "Please sign in to access this feature",
  "login_to_access": "Authentication required. Please sign in to access this section.",
  "farmer_details": "Farmer Contact Details", "owner_details": "Equipment Owner Details", "native_place": "Farm Location",
  "call_now": "Direct Call", "whatsapp": "WhatsApp Chat", "weather_native": "Current Weather at Farm Origin",
  "humidity": "Humidity", "wind": "Wind",
  "wx_clear": "Clear Sky", "wx_partly": "Partly Cloudy", "wx_cloudy": "Overcast", "wx_fog": "Dense Fog", "wx_drizzle": "Light Drizzle",
  "wx_rain": "Rain Showers", "wx_snow": "Snowfall", "wx_storm": "Thunderstorm",
  "book_title": "Confirm Booking", "book_sub": "Review terms and complete reservation", "qty": "Quantity (kg)",
  "confirm_pay": "Confirm & Proceed", "booked_ok": "confirmed successfully", "sms_sent": "Order details dispatched to your mobile number.",
  "start_date": "Rental Start Date", "end_date": "Rental End Date", "enter_qty": "Enter quantity in kilograms",
  "np_title": "New Community Discussion", "np_sub": "Share field experiences, crop disease queries, or market updates",
  "np_title_lbl": "Discussion Title", "np_content_lbl": "Detailed Explanation", "np_tags_lbl": "Tags (comma separated)",
  "np_title_ph": "What topic do you wish to discuss?", "np_content_ph": "Detail your experience, crop variety, soil conditions...", "np_tags_ph": "wheat, pest-control, Punjab",
  "publish": "Publish Post", "post_published": "Your post has been published to the community.", "fill_title": "Please provide both title and content",
  "good_day": "Good day,", "dash_overview": "Account Overview", "dash_settings": "Profile Settings",
  "active_listings": "Active Listings", "total_earnings": "Gross Earnings", "orders": "Completed Orders", "rating": "Trust Rating",
  "display_name": "Full Name", "save_changes": "Save Changes", "profile_updated": "Profile updated successfully.",
  "ad_title": "Administrative Governance", "recent_users": "Recently Registered Users", "disputes": "Dispute Resolution",
  "resolve": "Resolve Case", "resolved": "Dispute resolved successfully", "active": "Active", "th_name": "Full Name", "th_role": "Role", "th_status": "Status",
  "ad_total_users": "Registered Users", "ad_equip": "Equipment Fleet", "ad_crops": "Active Commodities", "ad_gmv": "Trade Volume",
  "just_now": "Just now", "f_desc": "India's premier digital agricultural ecosystem uniting farmers, traders, and logistics operators.",
  "platform": "Services", "resources": "Knowledge & Rates", "support": "Support & Legal", "equip_rental": "Machinery Rental",
  "crop_market": "Farm Commodity Trade", "transport_booking": "Freight Logistics", "labor_hiring": "Skilled Farm Labor",
  "weather_mandi": "Weather & APMC Mandi", "farmer_forum": "Advisory Forum", "crop_calendar": "Seasonal Calendar",
  "gov_schemes": "Kisan Welfare Schemes", "help_centre": "Kisan Helpdesk", "contact": "Contact Support", "privacy": "Privacy Policy",
  "terms": "Terms of Service", "rights": "All rights reserved.", "made_with": "Built with dedication for Indian Agriculture",
  "list_soon": "Listing module is ready for your entry", "razorpay": "Razorpay Escrow", "upi": "Instant UPI", "cod": "Cash on Delivery",
  "pay_via": "Payment Method", "delivery_addr": "Delivery Address", "pickup_loc": "Pickup Location", "delivery_loc": "Delivery Mandi",
  "workers_needed": "Number of Workers", "duration": "Work Duration (Days)",
  "list_modal_title": "Add New Listing", "item_name": "Title / Name", "price_lbl": "Price (INR)", "unit_lbl": "Unit",
  "location_lbl": "Location", "desc_lbl": "Description", "submit_listing": "Publish Listing", "listing_added": "Listing published successfully!"
}
}
LANG_NAMES = {"en": "English", "hi": "हिन्दी", "kn": "ಕನ್ನಡ", "ta": "தமிழ்", "te": "తెలుగు", "pa": "ਪੰਜਾਬੀ"}

# =====================================================================
# HTML TEMPLATE STRING
# =====================================================================
HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AgroLink - Agriculture Platform</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500;600;700&family=Noto+Sans+Kannada:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Sans+Tamil:wght@400;600;700&family=Noto+Sans+Telugu:wght@400;600;700&family=Noto+Sans+Gurmukhi:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
<style>
:root{
  --g9:#14532d;--g8:#166534;--g7:#15803d;--g6:#16a34a;--g5:#22c55e;--g4:#4ade80;--g3:#86efac;--g2:#bbf7d0;--g1:#dcfce7;--g0:#f0fdf4;
  --gold:#d97706;--earth:#b45309;--danger:#dc2626;--info:#0284c7;
  --bg:#f8faf6;--bg2:#ffffff;--bg3:#f0fdf4;--text:#0f172a;--text2:#334155;--text3:#64748b;--border:#cbd5e1;--border-light:#e2e8f0;
  --shadow:0 4px 20px rgba(22,163,74,.08);--shadow-lg:0 12px 36px rgba(22,163,74,.15);
  --r:16px;--rs:10px;--hh:68px;
  font-family:'DM Sans','Noto Sans Devanagari','Noto Sans Kannada','Noto Sans Tamil','Noto Sans Telugu','Noto Sans Gurmukhi',sans-serif;
}
[data-theme="dark"]{
  --bg:#09140d;--bg2:#112217;--bg3:#172e1f;--text:#f8fafc;--text2:#cbd5e1;--text3:#94a3b8;--border:#1e3d29;--border-light:#193322;
  --shadow:0 4px 24px rgba(0,0,0,.4);--shadow-lg:0 12px 40px rgba(0,0,0,.6);color-scheme:dark
}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:inherit;background:var(--bg);color:var(--text);min-height:100vh;transition:background .25s,color .25s;display:flex;flex-direction:column}
img{display:block}
.page{display:none;flex:1}.page.active{display:block;animation:fade .3s ease}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}

header{position:sticky;top:0;z-index:100;background:var(--bg2);border-bottom:1.5px solid var(--border-light);height:var(--hh);display:flex;align-items:center;padding:0 22px;gap:12px;box-shadow:var(--shadow)}
.logo{display:flex;align-items:center;gap:12px;cursor:pointer;text-decoration:none}
.logo-icon{width:40px;height:40px;background:linear-gradient(135deg,var(--g6),var(--g8));border-radius:10px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:18px}
.logo-text{font-family:'Syne',sans-serif;font-weight:800;font-size:22px;background:linear-gradient(135deg,var(--g7),var(--g5));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.logo-sub{font-size:10px;color:var(--text3);margin-top:-3px;letter-spacing:.4px;text-transform:uppercase;font-weight:600}
nav{display:flex;gap:4px;margin-left:auto}
.nav-btn{background:none;border:none;padding:9px 13px;border-radius:var(--rs);cursor:pointer;font:600 13px inherit;color:var(--text2);white-space:nowrap;display:flex;align-items:center;gap:7px;transition:all .2s}
.nav-btn:hover,.nav-btn.active{background:var(--g1);color:var(--g8)}
[data-theme="dark"] .nav-btn:hover,[data-theme="dark"] .nav-btn.active{background:var(--g9);color:var(--g3)}
.hactions{display:flex;align-items:center;gap:8px;margin-left:8px}
.lang-select{height:38px;padding:0 10px;border:1.5px solid var(--border);border-radius:10px;background:var(--bg2);color:var(--text);font-family:inherit;font-size:13px;font-weight:600;cursor:pointer}
.theme-switch{display:flex;background:var(--bg3);border:1.5px solid var(--border-light);border-radius:99px;padding:3px}
.theme-switch button{border:none;background:none;padding:6px 10px;border-radius:99px;cursor:pointer;font-family:inherit;font-size:12px;font-weight:600;color:var(--text3);display:flex;align-items:center;gap:5px}
.theme-switch button.active{background:var(--bg2);color:var(--g8);box-shadow:var(--shadow)}
.icon-btn{width:38px;height:38px;border-radius:10px;border:1.5px solid var(--border-light);background:var(--bg3);display:flex;align-items:center;justify-content:center;cursor:pointer;color:var(--text2);position:relative}
.icon-btn .badge{position:absolute;top:-4px;right:-4px;width:17px;height:17px;background:var(--earth);border-radius:50%;font-size:10px;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700}
.user-pill{display:flex;align-items:center;gap:8px;background:var(--bg3);border:1.5px solid var(--border-light);border-radius:99px;padding:4px 14px 4px 6px;cursor:pointer;transition:all .2s}
.user-avatar{width:32px;height:32px;border-radius:50%;overflow:hidden;background:var(--g3);display:flex;align-items:center;justify-content:center}
.user-avatar img{width:100%;height:100%;object-fit:cover}
.user-name{font-size:13px;font-weight:700}
.signout-hdr-btn{display:none;height:36px;padding:0 12px;border-radius:10px;border:1.5px solid #fecaca;background:#fee2e2;color:#991b1b;font-family:inherit;font-size:12px;font-weight:700;cursor:pointer;align-items:center;gap:6px;transition:all .2s}
.signout-hdr-btn.visible{display:inline-flex}
.signout-hdr-btn:hover{background:#fecaca}

.hero{min-height:calc(100vh - var(--hh));background:linear-gradient(165deg,rgba(240,253,244,.93) 0%,rgba(255,255,255,.92) 50%,rgba(254,243,199,.92) 100%),url("https://images.pexels.com/photos/440731/pexels-photo-440731.jpeg?auto=compress&cs=tinysrgb&w=1600") center/cover;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:50px 20px;text-align:center}
[data-theme="dark"] .hero{background:linear-gradient(165deg,rgba(17,34,23,.95),rgba(9,20,13,.96)),url("https://images.pexels.com/photos/440731/pexels-photo-440731.jpeg?auto=compress&cs=tinysrgb&w=1600") center/cover}
.hero-badge{display:inline-flex;align-items:center;gap:8px;background:var(--g1);border:1.5px solid var(--g3);border-radius:99px;padding:7px 18px;font-size:13px;font-weight:700;color:var(--g8);margin-bottom:24px}
.hero-title{font-family:'Syne',sans-serif;font-size:clamp(34px,6.5vw,68px);font-weight:800;line-height:1.1;margin-bottom:18px}
.accent{background:linear-gradient(135deg,var(--g7),var(--g5));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.accent2{background:linear-gradient(135deg,var(--earth),var(--gold));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero-sub{font-size:clamp(15px,2.2vw,18px);color:var(--text2);max-width:680px;line-height:1.6;margin-bottom:32px}
.hero-actions{display:flex;gap:14px;flex-wrap:wrap;justify-content:center}
.btn-primary{background:linear-gradient(135deg,var(--g7),var(--g6));color:#fff;border:none;padding:13px 26px;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer;box-shadow:0 4px 16px rgba(22,163,74,.35);font-family:inherit;display:inline-flex;align-items:center;justify-content:center;gap:8px;transition:all .2s}
.btn-primary:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(22,163,74,.4)}
.btn-secondary{background:var(--bg2);color:var(--g8);border:2px solid var(--g4);padding:13px 26px;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer;font-family:inherit;display:inline-flex;align-items:center;justify-content:center;gap:8px;transition:all .2s}
.btn-secondary:hover{background:var(--g0);transform:translateY(-2px)}

.hero-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:16px;max-width:980px;width:100%;margin-top:44px}
.hero-card{background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);overflow:hidden;cursor:pointer;transition:all .25s;text-align:center;box-shadow:var(--shadow)}
.hero-card:hover{transform:translateY(-5px);border-color:var(--g5);box-shadow:var(--shadow-lg)}
.hc-photo{height:88px;width:100%;overflow:hidden;position:relative}
.hc-photo img{width:100%;height:100%;object-fit:cover;transition:transform .4s}
.hero-card:hover .hc-photo img{transform:scale(1.08)}
.hc-content{padding:12px 10px}
.hc-title{font-size:14px;font-weight:700;font-family:'Syne',sans-serif}.hc-sub{font-size:11px;color:var(--text3);margin-top:4px}
.hero-stats{display:flex;gap:36px;margin-top:48px;flex-wrap:wrap;justify-content:center}
.stat-num{font-family:'Syne',sans-serif;font-size:32px;font-weight:800;color:var(--g7)}.stat-label{font-size:12px;color:var(--text3);font-weight:600;margin-top:2px}

.section{padding:34px 22px;max-width:1220px;margin:0 auto;width:100%}
.section-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:24px;flex-wrap:wrap;gap:12px}
.section-title{font-family:'Syne',sans-serif;font-size:24px;font-weight:800;display:flex;align-items:center;gap:10px}
.section-title i{color:var(--g6);font-size:22px}
.section-sub{font-size:14px;color:var(--text3);margin-top:3px}
.search-bar{display:flex;gap:10px;margin-bottom:24px;flex-wrap:wrap}
.search-input-wrap{flex:1;min-width:220px;position:relative}
.search-input-wrap i{position:absolute;left:14px;top:50%;transform:translateY(-50%);color:var(--text3)}
.search-input,.filter-select,.form-input{padding:12px 14px;border:1.5px solid var(--border-light);border-radius:var(--rs);background:var(--bg2);color:var(--text);font-size:14px;font-family:inherit;width:100%}
.search-input{padding-left:40px}
.filter-select{width:auto;cursor:pointer;font-weight:600}
.search-input:focus,.filter-select:focus,.form-input:focus{outline:none;border-color:var(--g5)}

.cards-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:22px}
.card{background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);overflow:hidden;transition:all .25s;cursor:pointer;box-shadow:var(--shadow)}
.card:hover{transform:translateY(-5px);box-shadow:var(--shadow-lg);border-color:var(--g4)}
.card-img{position:relative;height:190px;overflow:hidden;background:#e2e8f0}
.card-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .4s}
.card:hover .card-img img{transform:scale(1.05)}
.card-badge{position:absolute;top:10px;right:10px;padding:5px 12px;border-radius:99px;font-size:11px;font-weight:700;z-index:2;background:var(--g1);color:var(--g8);display:inline-flex;align-items:center;gap:5px;box-shadow:0 2px 8px rgba(0,0,0,.15)}
.badge-unavailable{background:#fee2e2;color:#991b1b}
.badge-emergency{background:#fef3c7;color:#92400e;left:10px;right:auto;animation:pulse 1.6s infinite}
@keyframes pulse{50%{opacity:.75}}
.card-body{padding:16px 18px}
.card-title{font-family:'Syne',sans-serif;font-weight:700;font-size:17px;margin-bottom:6px;line-height:1.3}
.card-meta{display:flex;align-items:center;gap:12px;font-size:12px;color:var(--text3);margin-bottom:12px;flex-wrap:wrap}
.card-meta span{display:inline-flex;align-items:center;gap:5px}
.card-price{font-family:'Syne',sans-serif;font-size:22px;font-weight:800;color:var(--g7)}
.card-price span{font-size:12px;font-weight:500;color:var(--text3)}
.card-footer{display:flex;align-items:center;justify-content:space-between;margin-top:14px;padding-top:12px;border-top:1px solid var(--border-light)}
.rating{font-size:13px;font-weight:700;color:var(--gold);display:inline-flex;align-items:center;gap:4px}
.btn-sm{padding:8px 16px;border-radius:var(--rs);font-size:13px;font-weight:700;border:none;cursor:pointer;font-family:inherit;display:inline-flex;align-items:center;gap:6px;transition:all .2s}
.btn-green{background:var(--g6);color:#fff}.btn-green:hover{background:var(--g7)}
.btn-outline{background:none;border:1.5px solid var(--g4);color:var(--g8)}
.btn-wa{background:#16a34a;color:#fff}.btn-call{background:var(--g7);color:#fff}

.emergency-banner{background:linear-gradient(135deg,#78350f,#b45309);border-radius:var(--r);padding:20px 24px;margin-bottom:26px;display:flex;align-items:center;gap:18px;color:#fff;box-shadow:var(--shadow)}
.emergency-banner i.banner-icon{font-size:32px;color:#fde047}
.eb-text h3{font-family:'Syne',sans-serif;font-size:18px;font-weight:800}.eb-text p{font-size:13px;opacity:.92;margin-top:3px}

.weather-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:18px;margin-bottom:30px}
.wx-card{background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);padding:20px;text-align:center;box-shadow:var(--shadow)}
.wx-card .wx-icon{font-size:42px;color:var(--gold);margin-bottom:8px}
.wx-card .temp{font-family:'Syne',sans-serif;font-size:32px;font-weight:800;color:var(--g7)}
.wx-meta{display:flex;justify-content:center;gap:14px;margin-top:12px;font-size:12px;color:var(--text3);flex-wrap:wrap}
.wx-meta span{display:inline-flex;align-items:center;gap:5px}
.wx-fc{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:14px}
.wx-fc div{background:var(--bg3);border-radius:var(--rs);padding:10px 6px;font-size:12px}

.mandi-table{width:100%;border-collapse:collapse;font-size:14px}
.mandi-table th{background:var(--g7);color:#fff;padding:12px 16px;text-align:left;font-weight:700}
.mandi-table td{padding:12px 16px;border-bottom:1px solid var(--border-light)}
.price-up{color:var(--g6);font-weight:700}.price-down{color:var(--danger);font-weight:700}

.forum-post{background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);padding:22px;margin-bottom:18px;box-shadow:var(--shadow)}
.fp-header{display:flex;align-items:center;gap:14px;margin-bottom:14px}
.fp-avatar{width:46px;height:46px;border-radius:50%;overflow:hidden;background:var(--g3);flex-shrink:0}
.fp-avatar img{width:100%;height:100%;object-fit:cover}
.fp-author{font-weight:700;font-size:15px}.fp-time{font-size:12px;color:var(--text3)}
.fp-title{font-family:'Syne',sans-serif;font-size:18px;font-weight:700;margin-bottom:8px}
.fp-content{font-size:14px;color:var(--text2);line-height:1.6;margin-bottom:14px}
.fp-tag{display:inline-block;background:var(--g1);color:var(--g9);padding:4px 10px;border-radius:99px;font-size:11px;font-weight:700;margin-right:6px}
.fp-actions{display:flex;gap:10px;margin-top:14px;border-top:1px solid var(--border-light);padding-top:12px}
.fp-action{background:none;border:none;color:var(--text3);font-size:13px;cursor:pointer;padding:7px 12px;border-radius:var(--rs);font-family:inherit;display:inline-flex;align-items:center;gap:6px;font-weight:600}
.fp-action:hover{background:var(--g0);color:var(--g7)}
.fp-action.liked{color:var(--earth)}
.fp-comments{border-top:1px solid var(--border-light);margin-top:14px;padding-top:14px;display:none}
.fc-body{background:var(--bg3);border-radius:var(--rs);padding:10px 14px;margin-bottom:8px;font-size:13px}
.fc-body b{color:var(--g8);display:block;font-size:12px;margin-bottom:3px}

.chat-layout{display:grid;grid-template-columns:300px 1fr;background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);overflow:hidden;height:600px;box-shadow:var(--shadow)}
.chat-sidebar{border-right:1.5px solid var(--border-light);overflow-y:auto}
.chat-sidebar-header{padding:16px 18px;border-bottom:1px solid var(--border-light);font-family:'Syne',sans-serif;font-weight:800;font-size:16px}
.chat-item{padding:14px 16px;cursor:pointer;border-bottom:1px solid var(--border-light);display:flex;align-items:center;gap:12px;transition:background .2s}
.chat-item:hover,.chat-item.active{background:var(--g0)}
.ci-avatar{width:42px;height:42px;border-radius:50%;overflow:hidden;background:var(--g3);flex-shrink:0}
.ci-avatar img{width:100%;height:100%;object-fit:cover}
.ci-info{flex:1;min-width:0}.ci-name{font-size:14px;font-weight:700}.ci-preview{font-size:12px;color:var(--text3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.chat-main{display:flex;flex-direction:column}
.chat-main-header{padding:16px 20px;border-bottom:1px solid var(--border-light);display:flex;align-items:center;gap:12px}
.chat-messages{flex:1;overflow-y:auto;padding:18px;display:flex;flex-direction:column;gap:10px}
.msg{max-width:70%;display:flex;flex-direction:column}.msg.sent{align-self:flex-end;align-items:flex-end}.msg.recv{align-self:flex-start}
.msg-bubble{padding:11px 16px;border-radius:18px;font-size:14px;line-height:1.5}
.msg.sent .msg-bubble{background:var(--g6);color:#fff}
.msg.recv .msg-bubble{background:var(--bg3);border:1px solid var(--border-light)}
.chat-input-area{padding:14px 18px;border-top:1px solid var(--border-light);display:flex;gap:10px}
.chat-input{flex:1;border:1.5px solid var(--border-light);border-radius:12px;padding:10px 14px;background:var(--bg);color:var(--text);font-family:inherit;resize:none;outline:none;min-height:42px}
.chat-send-btn{width:44px;height:44px;background:var(--g6);border:none;border-radius:12px;color:#fff;cursor:pointer;font-size:15px}

.modal-overlay{position:fixed;inset:0;background:rgba(0,0,0,.65);z-index:1000;display:none;align-items:center;justify-content:center;padding:16px;backdrop-filter:blur(4px)}
.modal-overlay.open{display:flex}
.modal{background:var(--bg2);border-radius:20px;padding:30px;width:100%;max-width:490px;position:relative;max-height:92vh;overflow-y:auto;animation:pop .25s ease;box-shadow:var(--shadow-lg)}
.modal.wide{max-width:680px}
@keyframes pop{from{opacity:0;transform:scale(.96)}to{opacity:1;transform:none}}
.modal-close{position:absolute;top:16px;right:16px;background:var(--bg3);border:none;width:34px;height:34px;border-radius:50%;cursor:pointer;font-size:16px;color:var(--text2);display:flex;align-items:center;justify-content:center}
.modal-title{font-family:'Syne',sans-serif;font-size:22px;font-weight:800;margin-bottom:6px;padding-right:32px;display:flex;align-items:center;gap:10px}
.modal-sub{font-size:13px;color:var(--text3);margin-bottom:20px}
.modal-hero{height:240px;border-radius:var(--r);overflow:hidden;position:relative;background:#cbd5e1;margin-bottom:18px}
.modal-hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.contact-card{border:1.5px solid var(--border-light);border-radius:var(--r);padding:18px;margin-bottom:16px;background:var(--bg3)}
.contact-head{display:flex;align-items:center;gap:14px;margin-bottom:12px}
.contact-head .fp-avatar{width:50px;height:50px}
.contact-actions{display:flex;gap:12px;margin-top:14px;flex-wrap:wrap}
.contact-actions a{text-decoration:none;flex:1;text-align:center;padding:11px;border-radius:var(--rs);font-weight:700;font-size:13px;display:inline-flex;align-items:center;justify-content:center;gap:8px}
.kv{font-size:13px;color:var(--text2);margin-top:5px;display:flex;align-items:center;gap:8px}.kv b{color:var(--text)}
.form-group{margin-bottom:15px}
.form-label{font-size:13px;font-weight:700;color:var(--text2);margin-bottom:6px;display:block}
.role-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px}
.role-option{border:1.5px solid var(--border-light);border-radius:var(--rs);padding:12px;cursor:pointer;text-align:center;transition:all .2s}
.role-option.selected{border-color:var(--g5);background:var(--g0)}
[data-theme="dark"] .role-option.selected{background:var(--g9)}
.ro-icon{font-size:20px;color:var(--g7);margin-bottom:4px}.ro-text{font-size:12px;font-weight:700}
.auth-toggle{text-align:center;margin-top:16px;font-size:13px;color:var(--text3)}
.auth-toggle a{color:var(--g6);font-weight:700;cursor:pointer}
.err{background:#fee2e2;color:#991b1b;border-radius:var(--rs);padding:10px 14px;font-size:13px;margin-bottom:14px;display:none;font-weight:600}
.err.show{display:block}

.quick-demo-box{background:var(--bg3);border:1.5px solid var(--g3);border-radius:var(--rs);padding:14px;margin-bottom:16px}
.quick-demo-title{font-size:12px;font-weight:700;color:var(--g8);margin-bottom:8px;text-transform:uppercase;letter-spacing:.3px}
.quick-demo-btns{display:flex;flex-wrap:wrap;gap:6px}
.demo-pill{background:var(--bg2);border:1px solid var(--border);border-radius:99px;padding:5px 12px;font-size:11px;font-weight:700;cursor:pointer;color:var(--text2);display:inline-flex;align-items:center;gap:5px;transition:all .2s}
.demo-pill:hover{background:var(--g1);border-color:var(--g5);color:var(--g9)}

.dashboard-header{background:linear-gradient(135deg,var(--g8),var(--g9));color:#fff;padding:28px 26px;border-radius:var(--r);margin-bottom:24px;box-shadow:var(--shadow)}
.dh-name{font-family:'Syne',sans-serif;font-size:26px;font-weight:800}
.dash-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-bottom:24px}
.dash-stat{background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);padding:20px;text-align:center;box-shadow:var(--shadow)}
.ds-icon{font-size:24px;color:var(--g6);margin-bottom:6px}.ds-num{font-family:'Syne',sans-serif;font-size:26px;font-weight:800;color:var(--g7)}.ds-label{font-size:12px;color:var(--text3);font-weight:600}

.admin-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:24px}
.admin-card{background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);padding:22px;box-shadow:var(--shadow)}
.ac-num{font-family:'Syne',sans-serif;font-size:28px;font-weight:800;color:var(--g7)}.ac-label{font-size:12px;color:var(--text3);font-weight:600}

.toast-container{position:fixed;bottom:24px;right:24px;z-index:2000;display:flex;flex-direction:column;gap:10px}
.toast{background:var(--bg2);border-left:4px solid var(--g5);border-radius:var(--rs);padding:14px 18px;box-shadow:var(--shadow-lg);font-size:14px;font-weight:600;min-width:280px;max-width:360px;animation:tin .3s ease;display:flex;align-items:center;gap:10px}
.toast.error{border-left-color:var(--danger)}.toast.warning{border-left-color:var(--gold)}
@keyframes tin{from{opacity:0;transform:translateX(100%)}to{opacity:1;transform:none}}

.notif-panel{position:fixed;top:var(--hh);right:0;width:380px;max-height:calc(100vh - var(--hh));background:var(--bg2);border-left:1.5px solid var(--border-light);box-shadow:-4px 0 24px rgba(0,0,0,.15);z-index:90;overflow-y:auto;transform:translateX(105%);transition:transform .3s}
.notif-panel.open{transform:none}
.notif-head{padding:18px 20px;border-bottom:1px solid var(--border-light);display:flex;justify-content:space-between;align-items:center;font-family:'Syne',sans-serif;font-weight:800;position:sticky;top:0;background:var(--bg2)}
.notif-item{padding:16px 20px;border-bottom:1px solid var(--border-light)}.notif-item.unread{background:var(--g0)}
.ni-title{font-size:14px;font-weight:700;margin-bottom:4px;display:flex;align-items:center;gap:8px}.ni-sub{font-size:12px;color:var(--text3);line-height:1.5}

.mobile-nav{display:none;position:fixed;bottom:0;left:0;right:0;background:var(--bg2);border-top:1.5px solid var(--border-light);z-index:100;padding:8px 0;box-shadow:0 -4px 16px rgba(0,0,0,.08)}
.mn-items{display:flex;justify-content:space-around}
.mn-item{display:flex;flex-direction:column;align-items:center;gap:4px;border:none;background:none;font-family:inherit;color:var(--text3);font-size:10px;font-weight:700;cursor:pointer}
.mn-item i{font-size:18px}
.mn-item.active{color:var(--g6)}

footer{background:var(--g9);color:rgba(255,255,255,.9);padding:46px 22px 26px;margin-top:auto}
.footer-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:32px;max-width:1220px;margin:0 auto}
.footer-brand p{font-size:13px;margin-top:12px;opacity:.8;line-height:1.6}
.footer-col h4{font-family:'Syne',sans-serif;font-size:15px;color:var(--g3);margin-bottom:14px}
.footer-col a{display:block;font-size:13px;color:rgba(255,255,255,.7);margin-bottom:8px;cursor:pointer;text-decoration:none;transition:color .2s}
.footer-col a:hover{color:#fff}
.footer-bottom{max-width:1220px;margin:32px auto 0;padding-top:20px;border-top:1px solid rgba(255,255,255,.12);display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;font-size:12px;opacity:.7}

@media(max-width:1060px){nav{display:none}}
@media(max-width:768px){
  .user-name{display:none}.mobile-nav{display:block}body{padding-bottom:66px}
  .chat-layout{grid-template-columns:1fr;height:520px}.chat-sidebar{display:none}
  .hero-stats{gap:20px}.section{padding:24px 16px}
  .notif-panel{width:100%}.lang-select{max-width:92px}
}
</style>
</head>
<body>

<header>
  <a class="logo" onclick="showPage('home')">
    <div class="logo-icon"><i class="fa-solid fa-seedling"></i></div>
    <div><div class="logo-text">AgroLink</div><div class="logo-sub" data-i18n="tagline">Connecting Agriculture</div></div>
  </a>
  <nav>
    <button class="nav-btn active" data-page="home" onclick="showPage('home')"><i class="fa-solid fa-house"></i> <span data-i18n="nav_home">Home</span></button>
    <button class="nav-btn" data-page="equipment" onclick="showPage('equipment')"><i class="fa-solid fa-tractor"></i> <span data-i18n="nav_equipment">Equipment</span></button>
    <button class="nav-btn" data-page="marketplace" onclick="showPage('marketplace')"><i class="fa-solid fa-wheat-awn"></i> <span data-i18n="nav_market">Market</span></button>
    <button class="nav-btn" data-page="transport" onclick="showPage('transport')"><i class="fa-solid fa-truck"></i> <span data-i18n="nav_transport">Transport</span></button>
    <button class="nav-btn" data-page="labor" onclick="showPage('labor')"><i class="fa-solid fa-people-group"></i> <span data-i18n="nav_labor">Labor</span></button>
    <button class="nav-btn" data-page="weather" onclick="showPage('weather')"><i class="fa-solid fa-cloud-sun"></i> <span data-i18n="nav_weather">Weather</span></button>
    <button class="nav-btn" data-page="forum" onclick="showPage('forum')"><i class="fa-solid fa-comments"></i> <span data-i18n="nav_forum">Forum</span></button>
    <button class="nav-btn" data-page="chat" onclick="showPage('chat')"><i class="fa-solid fa-message"></i> <span data-i18n="nav_chat">Chat</span></button>
  </nav>
  <div class="hactions">
    <select class="lang-select" id="langSel" onchange="setLang(this.value)">
      {% for code, name in lang_names.items() %}<option value="{{ code }}">{{ name }}</option>{% endfor %}
    </select>
    <div class="theme-switch">
      <button id="thDay" onclick="setTheme('light')"><i class="fa-solid fa-sun"></i><span data-i18n="day">Day</span></button>
      <button id="thNight" onclick="setTheme('dark')"><i class="fa-solid fa-moon"></i><span data-i18n="night">Night</span></button>
    </div>
    <div class="icon-btn" onclick="toggleNotif()"><i class="fa-solid fa-bell"></i><span class="badge">3</span></div>
    <div class="user-pill" onclick="handleUserClick()">
      <div class="user-avatar" id="headerAvatar"><i class="fa-solid fa-user"></i></div>
      <span class="user-name" id="headerName" data-i18n="login">Sign In</span>
    </div>
    <button class="signout-hdr-btn" id="headerSignOut" onclick="logout()" title="Sign Out">
      <i class="fa-solid fa-right-from-bracket"></i> <span data-i18n="logout">Sign Out</span>
    </button>
  </div>
</header>

<div class="notif-panel" id="notifPanel">
  <div class="notif-head"><span data-i18n="notifications">Notifications</span><button onclick="toggleNotif()" style="background:none;border:none;font-size:18px;cursor:pointer;color:var(--text3)"><i class="fa-solid fa-xmark"></i></button></div>
  <div class="notif-item unread"><div class="ni-title"><i class="fa-solid fa-circle-check" style="color:var(--g6)"></i> Booking Confirmed</div><div class="ni-sub">John Deere 5050D booking for Dec 1-3 is confirmed.</div></div>
  <div class="notif-item unread"><div class="ni-title"><i class="fa-solid fa-tag" style="color:var(--gold)"></i> New Bid on Your Crop</div><div class="ni-sub">Priya Exports bid INR 48/kg on your Basmati Rice.</div></div>
  <div class="notif-item unread"><div class="ni-title"><i class="fa-solid fa-triangle-exclamation" style="color:var(--danger)"></i> Emergency Produce Alert</div><div class="ni-sub">Fresh Spinach near your district is up for urgent dispatch.</div></div>
</div>

<!-- HOME PAGE -->
<div class="page active" id="page-home">
  <div class="hero">
    <div class="hero-badge"><i class="fa-solid fa-shield-halved"></i> <span data-i18n="hero_badge">India's Unified Agriculture Platform</span></div>
    <h1 class="hero-title">
      <span data-i18n="hero_t1">Grow More,</span><br>
      <span class="accent" data-i18n="hero_t2">Earn More</span><br>
      <span data-i18n="hero_t3">with</span> <span class="accent2">AgroLink</span>
    </h1>
    <p class="hero-sub" data-i18n="hero_sub">Connect farmers, wholesale buyers, machinery owners, transporters and agricultural workers on one verified platform.</p>
    <div class="hero-actions">
      <button class="btn-primary" onclick="handleGetStarted()"><span data-i18n="get_started">Get Started</span> <i class="fa-solid fa-arrow-right"></i></button>
      <button class="btn-secondary" onclick="showPage('marketplace')"><i class="fa-solid fa-store"></i> <span data-i18n="browse_market">Browse Market</span></button>
    </div>

    <div class="hero-cards">
      <div class="hero-card" onclick="showPage('equipment')">
        <div class="hc-photo"><img src="https://images.pexels.com/photos/19192267/pexels-photo-19192267.jpeg?auto=compress&cs=tinysrgb&w=400" alt="Tractor in Field"></div>
        <div class="hc-content"><div class="hc-title" data-i18n="c_rent">Rent Equipment</div><div class="hc-sub" data-i18n="c_rent_s">Tractors, harvesters & drones</div></div>
      </div>
      <div class="hero-card" onclick="showPage('marketplace')">
        <div class="hc-photo"><img src="https://images.pexels.com/photos/533280/pexels-photo-533280.jpeg?auto=compress&cs=tinysrgb&w=400" alt="Fresh Tomatoes Farm"></div>
        <div class="hc-content"><div class="hc-title" data-i18n="c_sell">Sell Crops</div><div class="hc-sub" data-i18n="c_sell_s">Direct mandi & buyer sales</div></div>
      </div>
      <div class="hero-card" onclick="showPage('transport')">
        <div class="hc-photo"><img src="https://images.pexels.com/photos/40123480/pexels-photo-40123480.jpeg?auto=compress&cs=tinysrgb&w=400" alt="Refrigerated Transport Truck"></div>
        <div class="hc-content"><div class="hc-title" data-i18n="c_transport">Book Transport</div><div class="hc-sub" data-i18n="c_transport_s">Refrigerated & bulk logistics</div></div>
      </div>
      <div class="hero-card" onclick="showPage('labor')">
        <div class="hc-photo"><img src="https://images.pexels.com/photos/9798988/pexels-photo-9798988.jpeg?auto=compress&cs=tinysrgb&w=400" alt="Farm Workers Harvesting"></div>
        <div class="hc-content"><div class="hc-title" data-i18n="c_labor">Hire Labor</div><div class="hc-sub" data-i18n="c_labor_s">Verified agricultural workers</div></div>
      </div>
      <div class="hero-card" onclick="showPage('weather')">
        <div class="hc-photo"><img src="https://images.pexels.com/photos/209831/pexels-photo-209831.jpeg?auto=compress&cs=tinysrgb&w=400" alt="Farm Weather Sky"></div>
        <div class="hc-content"><div class="hc-title" data-i18n="c_weather">Weather & Mandi</div><div class="hc-sub" data-i18n="c_weather_s">Live forecasts & mandi prices</div></div>
      </div>
      <div class="hero-card" onclick="showPage('forum')">
        <div class="hc-photo"><img src="https://images.pexels.com/photos/30269788/pexels-photo-30269788.jpeg?auto=compress&cs=tinysrgb&w=400" alt="Farmer Community Discussion"></div>
        <div class="hc-content"><div class="hc-title" data-i18n="c_comm">Community</div><div class="hc-sub" data-i18n="c_comm_s">Expert farmer discussions</div></div>
      </div>
    </div>

    <div class="hero-stats">
      <div><div class="stat-num">2.4L+</div><div class="stat-label" data-i18n="s_farmers">Active Farmers</div></div>
      <div><div class="stat-num">18K+</div><div class="stat-label" data-i18n="s_equip">Machinery Listed</div></div>
      <div><div class="stat-num">₹840Cr+</div><div class="stat-label" data-i18n="s_trans">Trading Volume</div></div>
      <div><div class="stat-num">28</div><div class="stat-label" data-i18n="s_states">States Connected</div></div>
    </div>
  </div>
</div>

<!-- EQUIPMENT PAGE -->
<div class="page" id="page-equipment">
  <div class="section">
    <div class="section-header">
      <div><div class="section-title"><i class="fa-solid fa-tractor"></i> <span data-i18n="eq_title">Equipment Rental</span></div><div class="section-sub" data-i18n="eq_sub">Rent tractors, combine harvesters, rotavators and drones near your farm</div></div>
      <button class="btn-primary btn-sm" onclick="openListingModal('equipment')"><i class="fa-solid fa-plus"></i> <span data-i18n="list_equipment">+ List Equipment</span></button>
    </div>
    <div class="search-bar">
      <div class="search-input-wrap"><i class="fa-solid fa-magnifying-glass"></i><input class="search-input" id="eqSearch" data-i18n-ph="search_equipment" placeholder="Search equipment by name or location..." oninput="renderEquipment()"></div>
      <select class="filter-select" id="eqCategory" onchange="renderEquipment()">
        <option value="" data-i18n="all_cat">All Categories</option>
        <option value="tractor" data-i18n="cat_tractor">Tractors</option>
        <option value="harvester" data-i18n="cat_harvester">Combine Harvesters</option>
        <option value="drone" data-i18n="cat_drone">Spraying Drones</option>
        <option value="seeder" data-i18n="cat_seeder">Seeders & Planters</option>
        <option value="rotavator" data-i18n="cat_rotavator">Rotavators</option>
        <option value="other" data-i18n="cat_other">Specialized Implements</option>
      </select>
      <select class="filter-select" id="eqAvail" onchange="renderEquipment()">
        <option value="" data-i18n="all_status">All Availability</option>
        <option value="available" data-i18n="available">Available</option>
        <option value="unavailable" data-i18n="booked">Booked</option>
      </select>
    </div>
    <div class="cards-grid" id="equipmentGrid"></div>
  </div>
</div>

<!-- MARKETPLACE PAGE -->
<div class="page" id="page-marketplace">
  <div class="section">
    <div class="section-header">
      <div><div class="section-title"><i class="fa-solid fa-wheat-awn"></i> <span data-i18n="mk_title">Crop Marketplace</span></div><div class="section-sub" data-i18n="mk_sub">Direct farm-gate trade between growers and verified wholesale buyers</div></div>
      <button class="btn-primary btn-sm" onclick="openListingModal('crop')"><i class="fa-solid fa-plus"></i> <span data-i18n="list_crop">+ List Crop</span></button>
    </div>
    <div class="emergency-banner">
      <i class="fa-solid fa-bolt-lightning banner-icon"></i>
      <div class="eb-text"><h3 data-i18n="em_title">Emergency Perishable Crop Sales</h3><p data-i18n="em_sub">Immediate dispatch required for farm-fresh produce to prevent post-harvest loss.</p></div>
      <button class="btn-sm" style="background:rgba(255,255,255,.2);color:#fff;margin-left:auto" onclick="showAllCrops()"><span data-i18n="view_all">View All</span></button>
    </div>
    <div class="cards-grid" id="emergencyGrid" style="margin-bottom:32px"></div>
    <div class="section-header"><div class="section-title"><i class="fa-solid fa-boxes-stacked"></i> <span data-i18n="all_crops">All Farm Listings</span></div></div>
    <div class="search-bar">
      <div class="search-input-wrap"><i class="fa-solid fa-magnifying-glass"></i><input class="search-input" id="cropSearch" data-i18n-ph="search_crops" placeholder="Search crops by name, category or region..." oninput="renderMarketplace()"></div>
      <select class="filter-select" id="cropCategory" onchange="renderMarketplace()">
        <option value="" data-i18n="all_cat">All Categories</option>
        <option value="grains" data-i18n="cat_grains">Grains & Cereals</option>
        <option value="vegetables" data-i18n="cat_veg">Vegetables</option>
        <option value="fruits" data-i18n="cat_fruit">Fruits</option>
        <option value="oilseeds" data-i18n="cat_oilseed">Oilseeds</option>
        <option value="fiber" data-i18n="cat_fiber">Fiber Crops</option>
      </select>
    </div>
    <div class="cards-grid" id="cropsGrid"></div>
  </div>
</div>

<!-- TRANSPORT PAGE -->
<div class="page" id="page-transport">
  <div class="section">
    <div class="section-header">
      <div><div class="section-title"><i class="fa-solid fa-truck-moving"></i> <span data-i18n="tr_title">Transport & Freight Booking</span></div><div class="section-sub" data-i18n="tr_sub">Reliable farm-to-mandi and inter-state agricultural freight logistics</div></div>
      <button class="btn-primary btn-sm" onclick="openListingModal('transport')"><i class="fa-solid fa-plus"></i> <span data-i18n="list_vehicle">+ List Vehicle</span></button>
    </div>
    <div class="cards-grid" id="transportGrid"></div>
  </div>
</div>

<!-- LABOR PAGE -->
<div class="page" id="page-labor">
  <div class="section">
    <div class="section-header">
      <div><div class="section-title"><i class="fa-solid fa-people-group"></i> <span data-i18n="lb_title">Agricultural Labor Hiring</span></div><div class="section-sub" data-i18n="lb_sub">Hire skilled teams for sowing, intercultural operations, and harvesting</div></div>
      <button class="btn-primary btn-sm" onclick="openListingModal('labor')"><i class="fa-solid fa-plus"></i> <span data-i18n="list_worker">+ Register as Worker</span></button>
    </div>
    <div class="cards-grid" id="laborGrid"></div>
  </div>
</div>

<!-- WEATHER & MANDI PAGE -->
<div class="page" id="page-weather">
  <div class="section">
    <div class="section-header">
      <div><div class="section-title"><i class="fa-solid fa-cloud-sun"></i> <span data-i18n="wx_title">Weather & Live Mandi Rates</span></div><div class="section-sub" data-i18n="wx_sub">Real-time meteorological insights and official APMC market rates</div></div>
    </div>
    <div class="weather-grid" id="weatherGrid"></div>
    <div class="section-header" style="margin-top:30px">
      <div><div class="section-title" style="font-size:20px"><i class="fa-solid fa-chart-line"></i> <span data-i18n="mandi_title">Mandi Market Prices</span></div><div class="section-sub" data-i18n="sample_mandi">Real-time APMC Mandi price feed</div></div>
    </div>
    <div style="overflow-x:auto;border-radius:var(--r);border:1.5px solid var(--border-light);box-shadow:var(--shadow)">
      <table class="mandi-table" id="mandiTable">
        <thead>
          <tr>
            <th data-i18n="th_crop">Crop Commodity</th>
            <th data-i18n="th_mandi">Mandi</th>
            <th data-i18n="th_price">Price (INR/Qtl)</th>
            <th data-i18n="th_change">Daily Trend</th>
            <th data-i18n="th_msp">Govt. MSP</th>
          </tr>
        </thead>
        <tbody></tbody>
      </table>
    </div>
  </div>
</div>

<!-- COMMUNITY FORUM PAGE -->
<div class="page" id="page-forum">
  <div class="section">
    <div class="section-header">
      <div><div class="section-title"><i class="fa-solid fa-comments"></i> <span data-i18n="fo_title">Farmer Advisory Community</span></div><div class="section-sub" data-i18n="fo_sub">Ask questions, share agronomic insights, and learn from progressive farmers</div></div>
      <button class="btn-primary btn-sm" onclick="openNewPost()"><i class="fa-solid fa-pen-to-square"></i> <span data-i18n="new_post">Create Post</span></button>
    </div>
    <div id="forumPosts"></div>
  </div>
</div>

<!-- CHAT PAGE -->
<div class="page" id="page-chat">
  <div class="section">
    <div class="section-title" style="margin-bottom:20px"><i class="fa-solid fa-message"></i> <span data-i18n="nav_chat">Direct Messages</span></div>
    <div class="chat-layout">
      <div class="chat-sidebar">
        <div class="chat-sidebar-header"><span data-i18n="conversations">Direct Messages</span></div>
        <div id="chatList"></div>
      </div>
      <div class="chat-main">
        <div class="chat-main-header">
          <div class="ci-avatar" id="chatAvatar"><img src="https://images.pexels.com/photos/2382325/pexels-photo-2382325.jpeg?auto=compress&cs=tinysrgb&w=120" alt=""></div>
          <div>
            <div style="font-weight:700" id="chatPartnerName" data-i18n="select_conv">Select a conversation</div>
            <div style="font-size:12px;color:var(--g6)"><i class="fa-solid fa-circle" style="font-size:8px"></i> <span data-i18n="online">Active</span></div>
          </div>
        </div>
        <div class="chat-messages" id="chatMessages">
          <div style="text-align:center;padding:50px 20px;color:var(--text3)">
            <div style="font-size:42px;margin-bottom:12px;color:var(--g5)"><i class="fa-solid fa-comments"></i></div>
            <div style="font-weight:700;font-size:16px" data-i18n="start_conv">Start a Conversation</div>
            <div style="font-size:13px;margin-top:6px" data-i18n="start_conv_sub">Select any grower or trader from the left panel to message</div>
          </div>
        </div>
        <div class="chat-input-area">
          <textarea class="chat-input" id="chatInput" rows="1" data-i18n-ph="type_msg" placeholder="Type your message..." onkeypress="handleChatKey(event)"></textarea>
          <button class="chat-send-btn" onclick="sendMessage()"><i class="fa-solid fa-paper-plane"></i></button>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- DASHBOARD PAGE -->
<div class="page" id="page-dashboard">
  <div class="section">
    <div class="dashboard-header" id="dashHeader"></div>
    <div class="dash-stats" id="dashStats"></div>
    <div id="dashTabs" style="display:flex;gap:8px;margin-bottom:20px;flex-wrap:wrap"></div>
    <div id="dashContents"></div>
  </div>
</div>

<!-- ADMIN PAGE -->
<div class="page" id="page-admin">
  <div class="section">
    <div class="section-title" style="margin-bottom:20px"><i class="fa-solid fa-shield-halved"></i> <span data-i18n="ad_title">Administrative Governance</span></div>
    <div class="admin-grid">
      <div class="admin-card"><div class="ac-num">2,41,456</div><div class="ac-label" data-i18n="ad_total_users">Registered Users</div></div>
      <div class="admin-card"><div class="ac-num">18,234</div><div class="ac-label" data-i18n="ad_equip">Equipment Fleet</div></div>
      <div class="admin-card"><div class="ac-num">94,201</div><div class="ac-label" data-i18n="ad_crops">Active Commodities</div></div>
      <div class="admin-card"><div class="ac-num">₹840Cr</div><div class="ac-label" data-i18n="ad_gmv">Platform Trade Volume</div></div>
    </div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px" id="adminGrid">
      <div class="admin-card"><div style="font-weight:700;margin-bottom:14px" data-i18n="recent_users">Recently Registered Users</div><table style="width:100%;font-size:13px" id="adminUsersTable"></table></div>
      <div class="admin-card"><div style="font-weight:700;margin-bottom:14px" data-i18n="disputes">Dispute Resolution</div><div id="adminDisputes"></div></div>
    </div>
  </div>
</div>

<!-- MOBILE BOTTOM NAVIGATION -->
<nav class="mobile-nav">
  <div class="mn-items">
    <button class="mn-item active" data-page="home" onclick="showPage('home')"><i class="fa-solid fa-house"></i><span data-i18n="nav_home">Home</span></button>
    <button class="mn-item" data-page="equipment" onclick="showPage('equipment')"><i class="fa-solid fa-tractor"></i><span data-i18n="nav_equipment">Equipment</span></button>
    <button class="mn-item" data-page="marketplace" onclick="showPage('marketplace')"><i class="fa-solid fa-wheat-awn"></i><span data-i18n="nav_market">Market</span></button>
    <button class="mn-item" data-page="weather" onclick="showPage('weather')"><i class="fa-solid fa-cloud-sun"></i><span data-i18n="nav_weather">Weather</span></button>
    <button class="mn-item" data-page="forum" onclick="showPage('forum')"><i class="fa-solid fa-comments"></i><span data-i18n="nav_forum">Forum</span></button>
    <button class="mn-item" data-page="dashboard" onclick="handleUserClick()"><i class="fa-solid fa-user"></i><span data-i18n="profile">Profile</span></button>
  </div>
</nav>

<!-- AUTH MODAL -->
<div class="modal-overlay" id="authModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('authModal')"><i class="fa-solid fa-xmark"></i></button>
    <div id="authContent"></div>
  </div>
</div>

<!-- NEW LISTING MODAL -->
<div class="modal-overlay" id="listingModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('listingModal')"><i class="fa-solid fa-xmark"></i></button>
    <div class="modal-title"><i class="fa-solid fa-plus-circle" style="color:var(--g6)"></i> <span data-i18n="list_modal_title">Add New Listing</span></div>
    <div class="modal-sub" id="listingSub">Publish a new item to AgroLink</div>
    <div class="err" id="listErr"></div>
    <input type="hidden" id="listKind" value="equipment">
    <div class="form-group">
      <label class="form-label" data-i18n="item_name">Title / Name</label>
      <input class="form-input" id="listTitle" placeholder="e.g., Mahindra 575 DI Tractor / Fresh Wheat">
    </div>
    <div class="form-group" id="listCatGroup">
      <label class="form-label" data-i18n="all_cat">Category</label>
      <select class="form-input" id="listCategory"></select>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
      <div class="form-group">
        <label class="form-label" data-i18n="price_lbl">Price (INR)</label>
        <input type="number" class="form-input" id="listPrice" min="1" placeholder="1000">
      </div>
      <div class="form-group" id="listExtraGroup">
        <label class="form-label" id="listExtraLabel">Unit / Quantity</label>
        <input type="text" class="form-input" id="listExtra" placeholder="day / 500">
      </div>
    </div>
    <div class="form-group">
      <label class="form-label" data-i18n="location_lbl">Location</label>
      <input class="form-input" id="listLocation" placeholder="District, State">
    </div>
    <div class="form-group">
      <label class="form-label" data-i18n="desc_lbl">Description</label>
      <textarea class="form-input" id="listDesc" rows="3" placeholder="Condition, availability, or quality details..."></textarea>
    </div>
    <button class="btn-primary" style="width:100%;padding:14px" onclick="submitListing()">
      <i class="fa-solid fa-check"></i> <span data-i18n="submit_listing">Publish Listing</span>
    </button>
  </div>
</div>

<!-- DETAIL MODAL -->
<div class="modal-overlay" id="detailModal">
  <div class="modal wide">
    <button class="modal-close" onclick="closeModal('detailModal')"><i class="fa-solid fa-xmark"></i></button>
    <div id="detailContent"></div>
  </div>
</div>

<!-- BOOKING MODAL -->
<div class="modal-overlay" id="bookingModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('bookingModal')"><i class="fa-solid fa-xmark"></i></button>
    <div class="modal-title"><i class="fa-solid fa-cart-shopping"></i> <span data-i18n="book_title">Confirm Booking</span></div>
    <div class="modal-sub" id="bookingSub"></div>
    <div id="bookingContent"></div>
  </div>
</div>

<!-- FORUM POST MODAL -->
<div class="modal-overlay" id="postModal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal('postModal')"><i class="fa-solid fa-xmark"></i></button>
    <div class="modal-title"><i class="fa-solid fa-pen-to-square"></i> <span data-i18n="np_title">New Community Discussion</span></div>
    <div class="modal-sub" data-i18n="np_sub">Share field experiences, crop disease queries, or market updates</div>
    <div class="form-group"><label class="form-label" data-i18n="np_title_lbl">Discussion Title</label><input class="form-input" id="postTitle" data-i18n-ph="np_title_ph" placeholder="What topic do you wish to discuss?"></div>
    <div class="form-group"><label class="form-label" data-i18n="np_content_lbl">Detailed Explanation</label><textarea class="form-input" id="postContent" rows="5" data-i18n-ph="np_content_ph" placeholder="Detail your experience, crop variety, soil conditions..."></textarea></div>
    <div class="form-group"><label class="form-label" data-i18n="np_tags_lbl">Tags</label><input class="form-input" id="postTags" data-i18n-ph="np_tags_ph" placeholder="wheat, pest-control, Punjab"></div>
    <button class="btn-primary" style="width:100%;padding:14px" onclick="submitPost()"><span data-i18n="publish">Publish Post</span></button>
  </div>
</div>

<div class="toast-container" id="toastContainer"></div>

<footer>
  <div class="footer-grid">
    <div class="footer-brand">
      <div class="logo">
        <div class="logo-icon"><i class="fa-solid fa-seedling"></i></div>
        <div class="logo-text" style="-webkit-text-fill-color:#fff">AgroLink</div>
      </div>
      <p data-i18n="f_desc">India's premier digital agricultural ecosystem uniting farmers, traders, equipment providers, and logistics operators.</p>
    </div>
    <div class="footer-col">
      <h4 data-i18n="platform">Services</h4>
      <a onclick="showPage('equipment')" data-i18n="equip_rental">Machinery Rental</a>
      <a onclick="showPage('marketplace')" data-i18n="crop_market">Farm Commodity Trade</a>
      <a onclick="showPage('transport')" data-i18n="transport_booking">Freight Logistics</a>
      <a onclick="showPage('labor')" data-i18n="labor_hiring">Skilled Farm Labor</a>
    </div>
    <div class="footer-col">
      <h4 data-i18n="resources">Knowledge & Rates</h4>
      <a onclick="showPage('weather')" data-i18n="weather_mandi">Weather & APMC Mandi</a>
      <a onclick="showPage('forum')" data-i18n="farmer_forum">Advisory Forum</a>
      <a onclick="showToast(t('list_soon'))" data-i18n="crop_calendar">Seasonal Calendar</a>
      <a onclick="showToast(t('list_soon'))" data-i18n="gov_schemes">Kisan Welfare Schemes</a>
    </div>
    <div class="footer-col">
      <h4 data-i18n="support">Support & Legal</h4>
      <a onclick="showToast('Helpline: 1800-123-AGRO')" data-i18n="help_centre">Kisan Helpdesk</a>
      <a onclick="showToast('support@agrolink.in')" data-i18n="contact">Contact Support</a>
      <a onclick="showToast('Privacy Policy: All farmer data is protected.')" data-i18n="privacy">Privacy Policy</a>
      <a onclick="showToast('Terms of Service: Standard Fair Trade terms.')" data-i18n="terms">Terms of Service</a>
    </div>
  </div>
  <div class="footer-bottom">
    <span>© 2026 AgroLink Technologies Pvt. Ltd. <span data-i18n="rights">All rights reserved.</span></span>
    <span data-i18n="made_with">Built with dedication for Indian Agriculture</span>
  </div>
</footer>

<script>
const I18N = {{ i18n | tojson }};
const EQUIP = {{ equipment | tojson }};
const CROPS = {{ crops | tojson }};
const TRANSPORT = {{ transport | tojson }};
const LABOR = {{ labor | tojson }};
const POSTS = {{ posts | tojson }};
const USERS = {{ users | tojson }};
const STATES = {{ states | tojson }};

let lang = 'en';
let currentUser = null;
let targetPageAfterLogin = null;
let currentChatRoom = null;
let activeBookingItem = null;
const chatData = {};

const DEMO_CHATS = [
  {id:'c1',name:'Singh Tractors',avatar:'https://images.pexels.com/photos/1222271/pexels-photo-1222271.jpeg?auto=compress&cs=tinysrgb&w=120',preview:'Tractor is prepped and available from Dec 1',time:'10m'},
  {id:'c2',name:'Priya Exports',avatar:'https://images.pexels.com/photos/774909/pexels-photo-774909.jpeg?auto=compress&cs=tinysrgb&w=120',preview:'Interested in purchasing 50 quintals Basmati Rice',time:'2h'},
  {id:'c3',name:'FastCrop Logistics',avatar:'https://images.pexels.com/photos/837358/pexels-photo-837358.jpeg?auto=compress&cs=tinysrgb&w=120',preview:'Reefer truck available for morning pickup',time:'1d'},
];

const MANDI = [
  {crop:'Wheat (Sharbati)',mandi:'Amritsar (Punjab)',price:2350,change:45,msp:2275},
  {crop:'Paddy (Basmati 1121)',mandi:'Karnal (Haryana)',price:4200,change:120,msp:2183},
  {crop:'Cotton (Medium Staple)',mandi:'Yavatmal (Maharashtra)',price:7200,change:200,msp:6620},
  {crop:'Onion (Nashik Red)',mandi:'Lasalgaon (Maharashtra)',price:1800,change:-250,msp:0},
  {crop:'Tomato (Hybrid)',mandi:'Azadpur (Delhi)',price:2200,change:400,msp:0},
  {crop:'Mustard (Yellow)',mandi:'Bharatpur (Rajasthan)',price:5400,change:80,msp:5650},
];

const WX_PLACES = ['Punjab','Haryana','Uttar Pradesh','Maharashtra','Karnataka','Tamil Nadu','Telangana','Bihar'];

function escapeHtml(str){
  return String(str ?? '')
    .replace(/&/g,'&amp;')
    .replace(/</g,'&lt;')
    .replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;')
    .replace(/'/g,'&#39;');
}

function t(k){
  return (I18N[lang] && I18N[lang][k]) || I18N.en[k] || k;
}

function applyI18n(){
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.dataset.i18n;
    if(key) el.textContent = t(key);
  });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    const key = el.dataset.i18nPh;
    if(key) el.placeholder = t(key);
  });
  document.getElementById('langSel').value = lang;
}

function eqName(e){
  return (e.name_i18n && e.name_i18n[lang]) || e.name;
}

function cropName(c){
  return (c.name_i18n && c.name_i18n[lang]) || c.name;
}

function setLang(l){
  if(!I18N[l]) return;
  lang = l;
  localStorage.setItem('agrolink_lang', l);
  applyI18n();
  updateUserUI();
  renderAll();
}

function setTheme(m){
  const dark = m === 'dark';
  document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
  document.getElementById('thDay').classList.toggle('active', !dark);
  document.getElementById('thNight').classList.toggle('active', dark);
  localStorage.setItem('agrolink_theme', dark ? 'dark' : 'light');
}

function showPage(name){
  if(name !== 'home' && !currentUser){
    showToast(t('login_to_access'), 'warning');
    targetPageAfterLogin = name;
    openAuth('login');
    return;
  }

  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  const pg = document.getElementById('page-' + name);
  if(pg) pg.classList.add('active');

  document.querySelectorAll('.nav-btn,.mn-item').forEach(b => {
    b.classList.toggle('active', b.dataset.page === name);
  });

  document.getElementById('notifPanel').classList.remove('open');
  window.scrollTo(0,0);
  renderPage(name);
}

function handleGetStarted(){
  if(currentUser){
    showPage(currentUser.role === 'admin' ? 'admin' : 'dashboard');
  } else {
    openAuth('register');
  }
}

function renderPage(n){
  if(n==='equipment') renderEquipment();
  if(n==='marketplace') renderMarketplace();
  if(n==='transport') renderTransport();
  if(n==='labor') renderLabor();
  if(n==='weather') renderWeatherPage();
  if(n==='forum') renderForum();
  if(n==='chat') renderChat();
  if(n==='dashboard') renderDashboard();
  if(n==='admin') renderAdmin();
}

function renderAll(){
  renderEquipment();
  renderMarketplace();
  renderTransport();
  renderLabor();
  renderWeatherPage();
  renderForum();
  renderChat();
}

// ===== LISTING MODAL & SUBMISSION =====
function openListingModal(kind){
  if(!currentUser){
    showToast(t('login_required'),'warning');
    targetPageAfterLogin = kind==='crop'?'marketplace':kind;
    return openAuth('login');
  }
  const errEl = document.getElementById('listErr');
  errEl.classList.remove('show');
  document.getElementById('listKind').value = kind;
  document.getElementById('listTitle').value = '';
  document.getElementById('listPrice').value = '';
  document.getElementById('listLocation').value = currentUser.state || '';
  document.getElementById('listDesc').value = '';

  const catGroup = document.getElementById('listCatGroup');
  const catSel = document.getElementById('listCategory');
  const extraGroup = document.getElementById('listExtraGroup');
  const extraLabel = document.getElementById('listExtraLabel');
  const extraInput = document.getElementById('listExtra');
  const subEl = document.getElementById('listingSub');

  if(kind === 'equipment'){
    subEl.textContent = t('eq_title');
    catGroup.style.display = 'block';
    catSel.innerHTML = `<option value="tractor">${t('cat_tractor')}</option><option value="harvester">${t('cat_harvester')}</option><option value="drone">${t('cat_drone')}</option><option value="seeder">${t('cat_seeder')}</option><option value="rotavator">${t('cat_rotavator')}</option><option value="other">${t('cat_other')}</option>`;
    extraGroup.style.display = 'block';
    extraLabel.textContent = 'Horsepower (HP)';
    extraInput.value = '50';
  } else if(kind === 'crop'){
    subEl.textContent = t('mk_title');
    catGroup.style.display = 'block';
    catSel.innerHTML = `<option value="grains">${t('cat_grains')}</option><option value="vegetables">${t('cat_veg')}</option><option value="fruits">${t('cat_fruit')}</option><option value="oilseeds">${t('cat_oilseed')}</option><option value="fiber">${t('cat_fiber')}</option>`;
    extraGroup.style.display = 'block';
    extraLabel.textContent = t('qty');
    extraInput.value = '500';
  } else if(kind === 'transport'){
    subEl.textContent = t('tr_title');
    catGroup.style.display = 'none';
    extraGroup.style.display = 'block';
    extraLabel.textContent = 'Capacity';
    extraInput.value = '10 tons';
  } else {
    subEl.textContent = t('lb_title');
    catGroup.style.display = 'none';
    extraGroup.style.display = 'block';
    extraLabel.textContent = t('workers_needed');
    extraInput.value = '6';
  }

  openModal('listingModal');
}

async function submitListing(){
  const kind = document.getElementById('listKind').value;
  const title = document.getElementById('listTitle').value.trim();
  const price = Number(document.getElementById('listPrice').value);
  const location = document.getElementById('listLocation').value.trim();
  const description = document.getElementById('listDesc').value.trim();
  const category = document.getElementById('listCategory').value;
  const extra = document.getElementById('listExtra').value.trim();
  const errEl = document.getElementById('listErr');

  if(!title || !price || price <= 0 || !location){
    errEl.textContent = t('fill_all');
    errEl.classList.add('show');
    return;
  }

  const payload = {
    kind, title, price, location,
    description: description || 'Verified listing on AgroLink.',
    category, extra,
    owner: currentUser.username,
    owner_name: currentUser.name
  };

  try {
    const r = await fetch('/api/listings', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload)
    });
    const res = await r.json();
    if(res.success && res.item){
      if(kind === 'equipment') { EQUIP.unshift(res.item); renderEquipment(); showPage('equipment'); }
      else if(kind === 'crop') { CROPS.unshift(res.item); renderMarketplace(); showPage('marketplace'); }
      else if(kind === 'transport') { TRANSPORT.unshift(res.item); renderTransport(); showPage('transport'); }
      else if(kind === 'labor') { LABOR.unshift(res.item); renderLabor(); showPage('labor'); }
      closeModal('listingModal');
      showToast(t('listing_added'));
    }
  } catch(e){
    errEl.textContent = 'Unable to publish listing right now.';
    errEl.classList.add('show');
  }
}

// ===== EQUIPMENT =====
function renderEquipment(){
  const s = (document.getElementById('eqSearch')?.value || '').toLowerCase();
  const cat = document.getElementById('eqCategory')?.value || '';
  const av = document.getElementById('eqAvail')?.value || '';
  const list = EQUIP.filter(e =>
    (!s || eqName(e).toLowerCase().includes(s) || e.location.toLowerCase().includes(s)) &&
    (!cat || e.category===cat) &&
    (!av || (av==='available') === e.available));

  const grid = document.getElementById('equipmentGrid');
  if(!grid) return;

  grid.innerHTML = list.map(e => `
    <div class="card" onclick="openDetail('equipment','${escapeHtml(e.id)}')">
      <div class="card-img">
        <img src="${escapeHtml(e.photo)}" loading="lazy" alt="${escapeHtml(eqName(e))}">
        <span class="card-badge ${e.available?'':'badge-unavailable'}">
          <i class="fa-solid ${e.available?'fa-circle-check':'fa-ban'}"></i> ${e.available?t('available'):t('booked')}
        </span>
      </div>
      <div class="card-body">
        <div class="card-title">${escapeHtml(eqName(e))}</div>
        <div class="card-meta">
          <span><i class="fa-solid fa-location-dot"></i> ${escapeHtml(e.location)}</span>
          ${e.hp>0?`<span><i class="fa-solid fa-gauge-high"></i> ${escapeHtml(e.hp)} HP</span>`:''}
        </div>
        <div class="card-price">INR ${Number(e.price).toLocaleString('en-IN')} <span>/ ${escapeHtml(e.unit)}</span></div>
        <div class="card-footer">
          <div class="rating"><i class="fa-solid fa-star"></i> ${e.rating} <span style="color:var(--text3);font-weight:500">(${e.reviews})</span></div>
          <button class="btn-sm ${e.available?'btn-green':'btn-outline'}" onclick="event.stopPropagation();${e.available?`openBooking('equipment','${escapeHtml(e.id)}')`:`showToast(t('unavailable'),'warning')`}">
            ${e.available?t('book_now'):t('unavailable')}
          </button>
        </div>
      </div>
    </div>`).join('');
}

// ===== MARKETPLACE =====
function cropCard(c){
  return `
  <div class="card" onclick="openDetail('crop','${escapeHtml(c.id)}')">
    <div class="card-img">
      <img src="${escapeHtml(c.photo)}" loading="lazy" alt="${escapeHtml(cropName(c))}">
      ${c.emergency
        ? `<span class="card-badge badge-emergency"><i class="fa-solid fa-bolt-lightning"></i> ${t('urgent_sale')}</span>`
        : `<span class="card-badge"><i class="fa-solid fa-circle-check"></i> ${escapeHtml(c.freshness)}</span>`}
    </div>
    <div class="card-body">
      <div class="card-title">${escapeHtml(cropName(c))}</div>
      <div class="card-meta">
        <span><i class="fa-solid fa-location-dot"></i> ${escapeHtml(c.location)}</span>
        <span><i class="fa-solid fa-boxes-stacked"></i> ${escapeHtml(c.quantity)} kg</span>
      </div>
      <div class="card-price">INR ${Number(c.price)} <span>/ kg</span></div>
      <div class="card-footer">
        <div class="rating"><i class="fa-solid fa-star"></i> ${c.rating} ${c.verified?`<span style="color:var(--g6);font-size:11px;margin-left:4px"><i class="fa-solid fa-check"></i> ${t('verified')}</span>`:''}</div>
        <button class="btn-sm btn-green" onclick="event.stopPropagation();openBooking('crop','${escapeHtml(c.id)}')">${t('buy_now')}</button>
      </div>
    </div>
  </div>`;
}

function renderMarketplace(){
  const s = (document.getElementById('cropSearch')?.value || '').toLowerCase();
  const cat = document.getElementById('cropCategory')?.value || '';
  const emGrid = document.getElementById('emergencyGrid');
  const crGrid = document.getElementById('cropsGrid');
  if(emGrid) emGrid.innerHTML = CROPS.filter(c=>c.emergency).map(cropCard).join('');
  if(crGrid) crGrid.innerHTML = CROPS.filter(c => (!s||cropName(c).toLowerCase().includes(s)||c.location.toLowerCase().includes(s)) && (!cat||c.category===cat)).map(cropCard).join('');
}

function showAllCrops(){
  document.getElementById('cropSearch').value = '';
  document.getElementById('cropCategory').value = '';
  renderMarketplace();
}

// ===== TRANSPORT / LABOR =====
function renderTransport(){
  const grid = document.getElementById('transportGrid');
  if(!grid) return;
  grid.innerHTML = TRANSPORT.map(tr => `
    <div class="card" onclick="openBooking('transport','${escapeHtml(tr.id)}')">
      <div class="card-img">
        <img src="${escapeHtml(tr.photo)}" loading="lazy" alt="${escapeHtml(tr.name)}">
        <span class="card-badge ${tr.available?'':'badge-unavailable'}">
          <i class="fa-solid ${tr.available?'fa-circle-check':'fa-ban'}"></i> ${tr.available?t('available'):t('busy')}
        </span>
      </div>
      <div class="card-body">
        <div class="card-title">${escapeHtml(tr.name)}</div>
        <div class="card-meta">
          <span><i class="fa-solid fa-location-dot"></i> ${escapeHtml(tr.location)}</span>
          <span><i class="fa-solid fa-weight-hanging"></i> ${escapeHtml(tr.capacity)}</span>
        </div>
        <div style="font-size:13px;color:var(--text2);margin-bottom:12px;line-height:1.5">${escapeHtml(tr.description)}</div>
        <div class="card-price">INR ${Number(tr.price).toLocaleString('en-IN')} <span>/ ${escapeHtml(tr.unit)}</span></div>
        <div class="card-footer">
          <div class="rating"><i class="fa-solid fa-star"></i> ${tr.rating} (${tr.reviews})</div>
          <button class="btn-sm btn-green" onclick="event.stopPropagation();openBooking('transport','${escapeHtml(tr.id)}')">${t('book')}</button>
        </div>
      </div>
    </div>`).join('');
}

function renderLabor(){
  const grid = document.getElementById('laborGrid');
  if(!grid) return;
  grid.innerHTML = LABOR.map(l => `
    <div class="card" onclick="openBooking('labor','${escapeHtml(l.id)}')">
      <div class="card-img">
        <img src="${escapeHtml(l.photo)}" loading="lazy" alt="${escapeHtml(l.name)}">
        <span class="card-badge"><i class="fa-solid fa-circle-check"></i> ${t('available')}</span>
      </div>
      <div class="card-body">
        <div class="card-title">${escapeHtml(l.name)}</div>
        <div class="card-meta">
          <span><i class="fa-solid fa-location-dot"></i> ${escapeHtml(l.location)}</span>
          <span><i class="fa-solid fa-people-group"></i> ${escapeHtml(l.workers)} ${t('workers')}</span>
        </div>
        <div style="margin-bottom:12px">${l.skills.map(s=>`<span class="fp-tag">${escapeHtml(s)}</span>`).join('')}</div>
        <div class="card-price">INR ${Number(l.daily_rate)} <span>${t('per_worker_day')}</span></div>
        <div class="card-footer">
          <div class="rating"><i class="fa-solid fa-star"></i> ${l.rating} (${l.reviews})</div>
          <button class="btn-sm btn-green" onclick="event.stopPropagation();openBooking('labor','${escapeHtml(l.id)}')">${t('hire')}</button>
        </div>
      </div>
    </div>`).join('');
}

// ===== WEATHER =====
function wxInfo(c){
  if(c===0) return ['fa-sun', 'wx_clear'];
  if(c<=2) return ['fa-cloud-sun', 'wx_partly'];
  if(c===3) return ['fa-cloud', 'wx_cloudy'];
  if(c<=48) return ['fa-smog', 'wx_fog'];
  if(c<=57) return ['fa-cloud-rain', 'wx_drizzle'];
  if(c<=67 || (c>=80&&c<=82)) return ['fa-cloud-showers-heavy', 'wx_rain'];
  if(c<=77 || (c>=85&&c<=86)) return ['fa-snowflake', 'wx_snow'];
  return ['fa-bolt-lightning', 'wx_storm'];
}

async function fetchWeather(lat, lng){
  const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lng}`+
    `&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code,precipitation`+
    `&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto&forecast_days=4`;
  const r = await fetch(url);
  if(!r.ok) throw new Error('weather');
  return r.json();
}

function dayName(d){
  try { return new Date(d+'T00:00').toLocaleDateString(lang==='en'?'en-IN':lang+'-IN',{weekday:'short'}); }
  catch(e){ return d.slice(5); }
}

function wxHTML(data, title){
  const c = data.current, d = data.daily;
  const [icClass, key] = wxInfo(c.weather_code);
  let fc = '';
  for(let i=1;i<=3;i++){
    const [fiClass] = wxInfo(d.weather_code[i]);
    fc += `<div style="text-align:center">
      <div style="font-weight:600">${dayName(d.time[i])}</div>
      <div style="font-size:18px;margin:5px 0;color:var(--gold)"><i class="fa-solid ${fiClass}"></i></div>
      <div style="font-weight:700">${Math.round(d.temperature_2m_max[i])}° / ${Math.round(d.temperature_2m_min[i])}°</div>
      <div style="color:var(--text3);font-size:11px"><i class="fa-solid fa-cloud-rain"></i> ${d.precipitation_probability_max[i]}%</div>
    </div>`;
  }
  return `<div class="wx-card" style="text-align:left">
    <div style="font-size:12px;color:var(--text3);margin-bottom:6px;font-weight:700"><i class="fa-solid fa-location-dot" style="color:var(--g6)"></i> ${escapeHtml(title)}</div>
    <div style="display:flex;align-items:center;gap:16px">
      <div class="wx-icon"><i class="fa-solid ${icClass}"></i></div>
      <div>
        <div class="temp">${Math.round(c.temperature_2m)}°C</div>
        <div style="font-size:13px;font-weight:600">${t(key)}</div>
      </div>
    </div>
    <div class="wx-meta">
      <span><i class="fa-solid fa-droplet" style="color:var(--info)"></i> ${t('humidity')} ${c.relative_humidity_2m}%</span>
      <span><i class="fa-solid fa-wind" style="color:var(--text3)"></i> ${t('wind')} ${c.wind_speed_10m} km/h</span>
      <span><i class="fa-solid fa-cloud-rain" style="color:var(--info)"></i> ${c.precipitation} mm</span>
    </div>
    <div class="wx-fc">${fc}</div>
  </div>`;
}

async function loadWeather(elId, lat, lng, title){
  const el = document.getElementById(elId);
  if(!el) return;
  try {
    const data = await fetchWeather(lat,lng);
    el.innerHTML = wxHTML(data, title);
  } catch(e){
    el.innerHTML = `
      <div class="wx-card" style="text-align:left">
        <div style="font-size:12px;color:var(--text3);margin-bottom:6px;font-weight:700"><i class="fa-solid fa-location-dot" style="color:var(--g6)"></i> ${escapeHtml(title)}</div>
        <div style="display:flex;align-items:center;gap:16px">
          <div class="wx-icon"><i class="fa-solid fa-sun"></i></div>
          <div>
            <div class="temp">28°C</div>
            <div style="font-size:13px;font-weight:600">${t('wx_clear')}</div>
          </div>
        </div>
        <div class="wx-meta">
          <span><i class="fa-solid fa-droplet" style="color:var(--info)"></i> ${t('humidity')} 52%</span>
          <span><i class="fa-solid fa-wind" style="color:var(--text3)"></i> ${t('wind')} 12 km/h</span>
        </div>
      </div>`;
  }
}

function renderWeatherPage(){
  const grid = document.getElementById('weatherGrid');
  if(!grid) return;
  grid.innerHTML = WX_PLACES.map((p,i) => `<div id="wx${i}"><div class="wx-card" style="padding:40px"><i class="fa-solid fa-spinner fa-spin"></i></div></div>`).join('');
  WX_PLACES.forEach((p,i) => {
    const s = STATES[p];
    if(s) loadWeather('wx'+i, s[0], s[1], p);
  });

  const tbody = document.querySelector('#mandiTable tbody');
  if(tbody){
    tbody.innerHTML = MANDI.map(m => `
      <tr>
        <td><strong>${escapeHtml(m.crop)}</strong></td>
        <td>${escapeHtml(m.mandi)}</td>
        <td><strong>INR ${m.price}</strong></td>
        <td class="${m.change>=0?'price-up':'price-down'}">
          <i class="fa-solid ${m.change>=0?'fa-arrow-trend-up':'fa-arrow-trend-down'}"></i> INR ${Math.abs(m.change)}
        </td>
        <td>${m.msp>0?'INR '+m.msp:t('na')}</td>
      </tr>`).join('');
  }
}

// ===== DETAIL MODAL =====
function openDetail(type, id){
  if(!currentUser){
    showToast(t('login_to_access'), 'warning');
    targetPageAfterLogin = type==='equipment'?'equipment':'marketplace';
    openAuth('login');
    return;
  }

  const item = type==='equipment' ? EQUIP.find(x=>x.id===id) : CROPS.find(x=>x.id===id);
  if(!item) return;
  const ownerKey = type==='equipment' ? item.owner : item.farmer;
  const u = USERS[ownerKey] || {name: item.owner_name || item.farmer_name || 'AgroLink Member', phone: '+91 98765 00000', state: 'Punjab', avatar: 'https://images.pexels.com/photos/2382325/pexels-photo-2382325.jpeg?auto=compress&cs=tinysrgb&w=120'};
  const title = type==='equipment' ? eqName(item) : cropName(item);
  const price = type==='equipment' ? `INR ${item.price} / ${item.unit}` : `INR ${item.price} / kg`;
  const isOwner = type==='equipment';
  const phone = (u.phone||'').replace(/\s/g,'');
  const waNum = phone.replace(/\D/g,'');

  document.getElementById('detailContent').innerHTML = `
    <div class="modal-title">${escapeHtml(title)}</div>
    <div class="modal-sub"><i class="fa-solid fa-location-dot"></i> ${escapeHtml(item.location)} · <strong>${escapeHtml(price)}</strong></div>
    <div class="modal-hero">
      <img src="${escapeHtml(item.photo)}" alt="${escapeHtml(title)}">
    </div>
    <div style="font-size:14px;color:var(--text2);margin-bottom:16px;line-height:1.6">${escapeHtml(item.description)}</div>
    <div class="contact-card">
      <div class="contact-head">
        <div class="fp-avatar"><img src="${escapeHtml(u.avatar)}" alt=""></div>
        <div>
          <div style="font-weight:700;font-size:15px">${escapeHtml(u.name||'')}</div>
          <div style="font-size:12px;color:var(--text3)">${isOwner?t('owner_details'):t('farmer_details')}</div>
        </div>
      </div>
      <div class="kv"><b><i class="fa-solid fa-phone"></i> ${t('phone')}:</b> ${escapeHtml(u.phone||'-')}</div>
      <div class="kv"><b><i class="fa-solid fa-location-dot"></i> ${t('native_place')}:</b> ${escapeHtml([u.village,u.district,u.state].filter(Boolean).join(', '))}</div>
      <div class="contact-actions">
        <a class="btn-call" href="tel:${escapeHtml(phone)}"><i class="fa-solid fa-phone"></i> ${t('call_now')}</a>
        <a class="btn-wa" href="https://wa.me/${escapeHtml(waNum)}" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp"></i> ${t('whatsapp')}</a>
      </div>
    </div>
    <div style="font-weight:700;margin:12px 0 10px;font-size:14px"><i class="fa-solid fa-cloud-sun" style="color:var(--gold)"></i> ${t('weather_native')}</div>
    <div id="detailWx"><div class="wx-card" style="padding:30px"><i class="fa-solid fa-spinner fa-spin"></i></div></div>
    <button class="btn-primary" style="width:100%;margin-top:16px;padding:14px" onclick="closeModal('detailModal');openBooking('${type}','${escapeHtml(id)}')">
      <i class="fa-solid fa-calendar-check"></i> ${t('book_now')}
    </button>`;
  openModal('detailModal');
  if(u.lat) loadWeather('detailWx', u.lat, u.lng, [u.village,u.district,u.state].filter(Boolean).join(', '));
}

// ===== BOOKING =====
function openBooking(type, id){
  if(!currentUser){
    showToast(t('login_required'), 'warning');
    targetPageAfterLogin = type==='equipment'?'equipment':type==='crop'?'marketplace':type;
    openAuth('login');
    return;
  }
  const list = {equipment:EQUIP, crop:CROPS, transport:TRANSPORT, labor:LABOR}[type];
  const item = list.find(x=>x.id===id);
  if(!item) return;
  const name = type==='equipment' ? eqName(item) : (type==='crop' ? cropName(item) : item.name);
  const price = item.price || item.daily_rate;
  activeBookingItem = {type, itemId: item.id, name, price};

  document.getElementById('bookingSub').textContent = t('book_sub');
  const fields = {
    equipment: `
      <div class="form-group"><label class="form-label">${t('start_date')}</label><input type="date" class="form-input" id="bkStart"></div>
      <div class="form-group"><label class="form-label">${t('end_date')}</label><input type="date" class="form-input" id="bkEnd"></div>`,
    crop: `
      <div class="form-group"><label class="form-label">${t('qty')}</label><input type="number" class="form-input" id="bkQty" placeholder="${t('enter_qty')}" value="500"></div>
      <div class="form-group"><label class="form-label">${t('delivery_addr')}</label><input class="form-input" id="bkAddr" placeholder="APMC Mandi / Warehouse address"></div>`,
    transport: `
      <div class="form-group"><label class="form-label">${t('pickup_loc')}</label><input class="form-input" id="bkPick" placeholder="Village farm location"></div>
      <div class="form-group"><label class="form-label">${t('delivery_loc')}</label><input class="form-input" id="bkDrop" placeholder="Destination Mandi"></div>`,
    labor: `
      <div class="form-group"><label class="form-label">${t('workers_needed')}</label><input type="number" class="form-input" id="bkWorkers" value="${item.workers||6}"></div>
      <div class="form-group"><label class="form-label">${t('duration')}</label><input type="number" class="form-input" id="bkDays" value="3"></div>`
  };

  document.getElementById('bookingContent').innerHTML = `
    <div style="background:var(--bg3);border:1.5px solid var(--border-light);border-radius:var(--rs);padding:14px;margin-bottom:16px">
      <div style="font-weight:700;color:var(--g8);font-size:16px">${escapeHtml(name)}</div>
      <div style="font-size:13px;color:var(--text3);margin-top:2px">INR ${price} · ${escapeHtml(item.location)}</div>
    </div>
    <div class="err" id="bkErr"></div>
    ${fields[type]}
    <div class="form-group">
      <label class="form-label">${t('pay_via')}</label>
      <div style="display:flex;gap:16px;flex-wrap:wrap;font-size:13px;font-weight:600">
        <label><input type="radio" name="pay" checked> ${t('razorpay')}</label>
        <label><input type="radio" name="pay"> ${t('upi')}</label>
        <label><input type="radio" name="pay"> ${t('cod')}</label>
      </div>
    </div>
    <button class="btn-primary" style="width:100%;padding:14px" onclick="confirmBooking()">
      <i class="fa-solid fa-lock"></i> ${t('confirm_pay')} (INR ${price})
    </button>`;
  openModal('bookingModal');
}

async function confirmBooking(){
  if(!activeBookingItem) return;
  const {type, itemId, name, price} = activeBookingItem;
  const errEl = document.getElementById('bkErr');

  if(type === 'equipment'){
    if(!document.getElementById('bkStart').value || !document.getElementById('bkEnd').value){
      errEl.textContent = t('fill_all'); errEl.classList.add('show'); return;
    }
  } else if(type === 'crop'){
    if(!Number(document.getElementById('bkQty').value) || !document.getElementById('bkAddr').value.trim()){
      errEl.textContent = t('fill_all'); errEl.classList.add('show'); return;
    }
  } else if(type === 'transport'){
    if(!document.getElementById('bkPick').value.trim() || !document.getElementById('bkDrop').value.trim()){
      errEl.textContent = t('fill_all'); errEl.classList.add('show'); return;
    }
  }

  try {
    await fetch('/api/booking', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({type, item_id: itemId, price, user: currentUser ? currentUser.username : 'guest'})
    });
  } catch(e){}

  closeModal('bookingModal');
  activeBookingItem = null;
  showToast(`${name} ${t('booked_ok')}`);
  setTimeout(()=>showToast(t('sms_sent')), 1600);
}

// ===== AUTH =====
function authErr(msg){
  const e = document.getElementById('authErr');
  if(e){ e.textContent = msg; e.classList.add('show'); }
}

function openAuth(mode){
  const c = document.getElementById('authContent');
  if(mode==='login'){
    c.innerHTML = `
      <div class="modal-title"><i class="fa-solid fa-right-to-bracket" style="color:var(--g6)"></i> <span>${t('welcome_back')}</span></div>
      <div class="modal-sub">${t('signin_sub')}</div>
      <div class="quick-demo-box">
        <div class="quick-demo-title">${t('demo_accounts')}</div>
        <div class="quick-demo-btns">
          <div class="demo-pill" onclick="quickFill('9876543210','pass123')"><i class="fa-solid fa-wheat-awn"></i> Farmer</div>
          <div class="demo-pill" onclick="quickFill('9811122334','pass123')"><i class="fa-solid fa-store"></i> Buyer</div>
          <div class="demo-pill" onclick="quickFill('9727055612','pass123')"><i class="fa-solid fa-tractor"></i> Owner</div>
          <div class="demo-pill" onclick="quickFill('9910045678','pass123')"><i class="fa-solid fa-truck"></i> Transport</div>
          <div class="demo-pill" onclick="quickFill('admin','admin123')"><i class="fa-solid fa-shield-halved"></i> Admin</div>
        </div>
      </div>
      <div class="err" id="authErr"></div>
      <div class="form-group">
        <label class="form-label">${t('phone')}</label>
        <input class="form-input" id="loginId" placeholder="98765 43210 or username">
      </div>
      <div class="form-group">
        <label class="form-label">${t('password')}</label>
        <input type="password" class="form-input" id="loginPass" placeholder="${t('enter_pass')}" onkeypress="if(event.key==='Enter')doLogin()">
      </div>
      <button class="btn-primary" style="width:100%;padding:14px" onclick="doLogin()">${t('sign_in')}</button>
      <div class="auth-toggle">${t('no_account')} <a onclick="openAuth('register')">${t('create_one')}</a></div>`;
  } else {
    const stateOpts = Object.keys(STATES).map(s=>`<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`).join('');
    c.innerHTML = `
      <div class="modal-title"><i class="fa-solid fa-user-plus" style="color:var(--g6)"></i> <span>${t('join_title')}</span></div>
      <div class="modal-sub">${t('join_sub')}</div>
      <div class="err" id="authErr"></div>
      <div class="form-group"><label class="form-label">${t('full_name')}</label><input class="form-input" id="regName" placeholder="Kisan Name"></div>
      <div class="form-group"><label class="form-label">${t('phone')}</label><input class="form-input" id="regPhone" placeholder="98765 43210"></div>
      <div class="form-group"><label class="form-label">${t('state')}</label><select class="form-input" id="regState">${stateOpts}</select></div>
      <div class="form-group"><label class="form-label">${t('create_pass')}</label><input type="password" class="form-input" id="regPass" placeholder="Password"></div>
      <div class="form-group"><label class="form-label">${t('i_am')}</label></div>
      <div class="role-grid">
        <div class="role-option selected" onclick="selectRole(this,'farmer')"><div class="ro-icon"><i class="fa-solid fa-wheat-awn"></i></div><div class="ro-text">${t('r_farmer')}</div></div>
        <div class="role-option" onclick="selectRole(this,'buyer')"><div class="ro-icon"><i class="fa-solid fa-store"></i></div><div class="ro-text">${t('r_buyer')}</div></div>
        <div class="role-option" onclick="selectRole(this,'equipment_owner')"><div class="ro-icon"><i class="fa-solid fa-tractor"></i></div><div class="ro-text">${t('r_equip')}</div></div>
        <div class="role-option" onclick="selectRole(this,'transport')"><div class="ro-icon"><i class="fa-solid fa-truck"></i></div><div class="ro-text">${t('r_transport')}</div></div>
      </div>
      <input type="hidden" id="regRole" value="farmer">
      <button class="btn-primary" style="width:100%;padding:14px" onclick="doRegister()">${t('create_account')}</button>
      <div class="auth-toggle">${t('have_account')} <a onclick="openAuth('login')">${t('sign_in_link')}</a></div>`;
  }
  openModal('authModal');
}

function quickFill(id, pass){
  document.getElementById('loginId').value = id;
  document.getElementById('loginPass').value = pass;
  doLogin();
}

function selectRole(el, role){
  document.querySelectorAll('.role-option').forEach(r=>r.classList.remove('selected'));
  el.classList.add('selected');
  document.getElementById('regRole').value = role;
}

async function postJSON(url, body){
  const r = await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  return {status:r.status, data: await r.json()};
}

async function doLogin(){
  const id = (document.getElementById('loginId')?.value || '').trim();
  const pw = (document.getElementById('loginPass')?.value || '').trim();
  if(!id || !pw) return authErr(t('fill_all'));
  const res = await postJSON('/api/login', {identifier:id, password:pw});
  if(res.status===404) return authErr(t('no_account_found'));
  if(res.status===401) return authErr(t('invalid_creds'));
  if(!res.data.success) return authErr(res.data.error);

  setSession(res.data.username, res.data.user);
  closeModal('authModal');
  showToast(`${t('welcome_name')}, ${res.data.user.name}`);

  const dest = targetPageAfterLogin || (res.data.username==='admin' ? 'admin' : 'dashboard');
  targetPageAfterLogin = null;
  showPage(dest);
}

async function doRegister(){
  const body = {
    name: document.getElementById('regName').value.trim(),
    phone: document.getElementById('regPhone').value.trim(),
    state: document.getElementById('regState').value,
    password: document.getElementById('regPass').value.trim(),
    role: document.getElementById('regRole').value,
  };
  if(!body.name || !body.phone || !body.password) return authErr(t('fill_all'));
  const res = await postJSON('/api/register', body);
  if(res.status===409) return authErr(t('already_registered'));
  if(res.status===400) return authErr(t('bad_phone'));

  USERS[res.data.username] = res.data.user;
  setSession(res.data.username, res.data.user);
  closeModal('authModal');
  showToast(`${t('welcome_new')}, ${body.name}`);

  const dest = targetPageAfterLogin || 'dashboard';
  targetPageAfterLogin = null;
  showPage(dest);
}

function setSession(username, user){
  currentUser = {...user, username};
  USERS[username] = {...user};
  localStorage.setItem('agrolink_user', username);
  updateUserUI();
}

function logout(){
  currentUser = null;
  targetPageAfterLogin = null;
  localStorage.removeItem('agrolink_user');
  updateUserUI();
  showPage('home');
  showToast(t('logged_out'));
}

function updateUserUI(){
  const av = document.getElementById('headerAvatar');
  const nm = document.getElementById('headerName');
  const signOutBtn = document.getElementById('headerSignOut');
  if(currentUser){
    av.innerHTML = `<img src="${escapeHtml(currentUser.avatar)}" alt="${escapeHtml(currentUser.name)}">`;
    nm.removeAttribute('data-i18n');
    nm.textContent = currentUser.name.split(' ')[0];
    signOutBtn.classList.add('visible');
  } else {
    av.innerHTML = '<i class="fa-solid fa-user"></i>';
    nm.setAttribute('data-i18n','login');
    nm.textContent = t('login');
    signOutBtn.classList.remove('visible');
  }
}

function handleUserClick(){
  if(!currentUser) return openAuth('login');
  showPage(currentUser.role==='admin' ? 'admin' : 'dashboard');
}

// ===== DASHBOARD & ADMIN =====
function renderDashboard(){
  if(!currentUser){
    showPage('home');
    openAuth('login');
    return;
  }
  document.getElementById('dashHeader').innerHTML = `
    <div style="font-size:14px;opacity:.9">${t('good_day')}</div>
    <div class="dh-name">${escapeHtml(currentUser.name)}</div>
    <div style="margin-top:10px;display:flex;gap:12px;align-items:center;flex-wrap:wrap">
      <span style="background:rgba(255,255,255,.18);padding:5px 14px;border-radius:99px;font-size:12px;font-weight:700">
        ${escapeHtml(roleLabel(currentUser.role))} · <i class="fa-solid fa-phone"></i> ${escapeHtml(currentUser.phone||'')}
      </span>
      <button class="btn-sm" style="background:rgba(255,255,255,.22);color:#fff" onclick="logout()">
        <i class="fa-solid fa-right-from-bracket"></i> ${t('logout')}
      </button>
    </div>`;

  const myCount = EQUIP.length + CROPS.length;
  const stats = [
    ['fa-list-check', t('active_listings'), String(myCount)],
    ['fa-indian-rupee-sign', t('total_earnings'), '₹2.4L'],
    ['fa-box', t('orders'), '8'],
    ['fa-star', t('rating'), currentUser.rating || '4.8']
  ];

  document.getElementById('dashStats').innerHTML = stats.map(s => `
    <div class="dash-stat">
      <div class="ds-icon"><i class="fa-solid ${s[0]}"></i></div>
      <div class="ds-num">${s[2]}</div>
      <div class="ds-label">${s[1]}</div>
    </div>`).join('');

  const tabs = [
    [t('dash_overview'), `
      <div style="padding:32px;text-align:center;color:var(--text3);background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r)">
        <i class="fa-solid fa-circle-check" style="font-size:36px;color:var(--g6);margin-bottom:12px"></i><br>
        <strong style="color:var(--text)">${escapeHtml(roleLabel(currentUser.role))} Dashboard Active</strong><br>
        <span style="font-size:13px">${escapeHtml(currentUser.village || 'Field location')}, ${escapeHtml(currentUser.state || '')}</span>
        <div style="margin-top:18px;display:flex;gap:10px;justify-content:center;flex-wrap:wrap">
          <button class="btn-primary btn-sm" onclick="openListingModal('crop')"><i class="fa-solid fa-plus"></i> ${t('list_crop')}</button>
          <button class="btn-secondary btn-sm" onclick="openListingModal('equipment')"><i class="fa-solid fa-plus"></i> ${t('list_equipment')}</button>
        </div>
      </div>`],
    [t('dash_settings'), `
      <div style="max-width:440px;background:var(--bg2);border:1.5px solid var(--border-light);border-radius:var(--r);padding:22px">
        <div class="form-group"><label class="form-label">${t('display_name')}</label><input class="form-input" id="setNm" value="${escapeHtml(currentUser.name)}"></div>
        <div class="form-group"><label class="form-label">${t('phone')}</label><input class="form-input" id="setPh" value="${escapeHtml(currentUser.phone||'')}"></div>
        <button class="btn-primary" onclick="saveProfileSettings()">${t('save_changes')}</button>
      </div>`]
  ];

  document.getElementById('dashTabs').innerHTML = tabs.map((tb,i)=>`
    <button class="btn-sm ${i===0?'btn-green':'btn-outline'}" onclick="dashTab(${i})">${tb[0]}</button>`).join('');
  document.getElementById('dashContents').innerHTML = `<div id="dashBody">${tabs[0][1]}</div>`;
  window._dashTabs = tabs;
}

function saveProfileSettings(){
  const nm = document.getElementById('setNm').value.trim();
  const ph = document.getElementById('setPh').value.trim();
  if(!nm) return showToast(t('fill_all'), 'warning');
  currentUser.name = nm;
  if(ph) currentUser.phone = ph;
  if(USERS[currentUser.username]){
    USERS[currentUser.username].name = nm;
    if(ph) USERS[currentUser.username].phone = ph;
  }
  updateUserUI();
  renderDashboard();
  showToast(t('profile_updated'));
}

function dashTab(i){
  document.getElementById('dashBody').innerHTML = window._dashTabs[i][1];
  document.querySelectorAll('#dashTabs button').forEach((b, idx) => {
    b.className = `btn-sm ${idx===i?'btn-green':'btn-outline'}`;
  });
}

function renderAdmin(){
  document.getElementById('adminUsersTable').innerHTML =
    `<tr><th style="text-align:left;padding:8px">${t('th_name')}</th><th style="text-align:left">${t('th_role')}</th><th style="text-align:left">${t('th_status')}</th></tr>` +
    Object.values(USERS).slice(0,8).map(v=>`
      <tr>
        <td style="padding:8px"><img src="${escapeHtml(v.avatar)}" style="width:24px;height:24px;border-radius:50%;object-fit:cover;vertical-align:middle;margin-right:6px"> ${escapeHtml(v.name)}</td>
        <td>${escapeHtml(roleLabel(v.role))}</td>
        <td style="color:var(--g6);font-weight:700"><i class="fa-solid fa-circle" style="font-size:8px"></i> ${t('active')}</td>
      </tr>`).join('');

  document.getElementById('adminDisputes').innerHTML = [
    'Payment escrow verification - Ramesh vs Priya (INR 45,000)',
    'Machinery operational claim - Singh Tractors (INR 12,000)'
  ].map(d=>`
    <div style="display:flex;justify-content:space-between;gap:8px;align-items:center;padding:12px;border:1px solid var(--border-light);border-radius:var(--rs);margin-bottom:8px;font-size:13px">
      <span><i class="fa-solid fa-scale-balanced" style="color:var(--gold);margin-right:8px"></i> ${escapeHtml(d)}</span>
      <button class="btn-sm btn-green" onclick="showToast('${escapeHtml(t('resolved'))}')">${t('resolve')}</button>
    </div>`).join('');
}

function roleLabel(r){
  return {
    farmer: t('r_farmer'),
    buyer: t('r_buyer'),
    equipment_owner: t('r_equip'),
    transport: t('r_transport'),
    admin: 'Administrator'
  }[r] || r;
}

// ===== FORUM =====
function renderForum(){
  const container = document.getElementById('forumPosts');
  if(!container) return;
  container.innerHTML = POSTS.map(p => `
    <div class="forum-post">
      <div class="fp-header">
        <div class="fp-avatar"><img src="${escapeHtml(p.avatar)}" alt=""></div>
        <div><div class="fp-author">${escapeHtml(p.author_name)}</div><div class="fp-time">${escapeHtml(p.time)}</div></div>
      </div>
      <div class="fp-title">${escapeHtml(p.title)}</div>
      <div class="fp-content">${escapeHtml(p.content)}</div>
      <div>${p.tags.map(tg=>`<span class="fp-tag">#${escapeHtml(tg)}</span>`).join('')}</div>
      <div class="fp-actions">
        <button class="fp-action" onclick="likePost('${escapeHtml(p.id)}',this)"><i class="fa-solid fa-heart"></i> ${p.likes}</button>
        <button class="fp-action" onclick="toggleComments('${escapeHtml(p.id)}')"><i class="fa-solid fa-comment"></i> ${p.comments.length} ${t('comments')}</button>
      </div>
      <div class="fp-comments" id="comments-${escapeHtml(p.id)}">
        ${p.comments.map(c=>`<div class="fc-body"><b>${escapeHtml(c.author)}</b>${escapeHtml(c.text)}</div>`).join('')}
        <div style="display:flex;gap:8px;margin-top:10px">
          <input class="search-input" style="padding:8px 12px" id="ci-${escapeHtml(p.id)}" placeholder="${t('write_comment')}" onkeypress="if(event.key==='Enter')addComment('${escapeHtml(p.id)}')">
          <button class="btn-sm btn-green" onclick="addComment('${escapeHtml(p.id)}')">${t('post')}</button>
        </div>
      </div>
    </div>`).join('');
}

function likePost(id, btn){
  const p = POSTS.find(x=>x.id===id);
  if(!p) return;
  p.likes++;
  btn.classList.add('liked');
  btn.innerHTML = `<i class="fa-solid fa-heart"></i> ${p.likes}`;
  showToast(t('post_liked'));
}

function toggleComments(id){
  const el = document.getElementById('comments-'+id);
  if(el) el.style.display = el.style.display==='block' ? 'none' : 'block';
}

function addComment(id){
  const inp = document.getElementById('ci-'+id);
  if(!inp || !inp.value.trim()) return;
  const p = POSTS.find(x=>x.id===id);
  p.comments.push({author: currentUser?currentUser.name:'Verified Grower', text: inp.value.trim()});
  renderForum();
  toggleComments(id);
  showToast(t('comment_added'));
}

function openNewPost(){
  if(!currentUser){
    showToast(t('login_required'),'warning');
    targetPageAfterLogin = 'forum';
    return openAuth('login');
  }
  openModal('postModal');
}

async function submitPost(){
  const title = document.getElementById('postTitle').value.trim();
  const content = document.getElementById('postContent').value.trim();
  if(!title || !content) return showToast(t('fill_title'),'warning');
  const tags = document.getElementById('postTags').value.split(',').map(x=>x.trim()).filter(Boolean);

  const newPost = {
    id: 'p'+Date.now(),
    author_name: currentUser.name,
    avatar: currentUser.avatar,
    title,
    content,
    tags,
    likes: 0,
    comments: [],
    time: t('just_now')
  };
  POSTS.unshift(newPost);
  try {
    await fetch('/api/posts', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(newPost)
    });
  } catch(e){}

  ['postTitle','postContent','postTags'].forEach(i=>document.getElementById(i).value='');
  closeModal('postModal');
  showPage('forum');
  showToast(t('post_published'));
}

// ===== CHAT =====
function renderChat(){
  const list = document.getElementById('chatList');
  if(!list) return;
  list.innerHTML = DEMO_CHATS.map(c => `
    <div class="chat-item ${currentChatRoom===c.id?'active':''}" onclick="openChatRoom('${escapeHtml(c.id)}','${escapeHtml(c.name)}','${escapeHtml(c.avatar)}')">
      <div class="ci-avatar"><img src="${escapeHtml(c.avatar)}" alt=""></div>
      <div class="ci-info"><div class="ci-name">${escapeHtml(c.name)}</div><div class="ci-preview">${escapeHtml(c.preview)}</div></div>
      <div class="ci-time">${escapeHtml(c.time)}</div>
    </div>`).join('');
}

function openChatRoom(id, name, avatarUrl){
  currentChatRoom = id;
  document.getElementById('chatPartnerName').textContent = name;
  document.getElementById('chatAvatar').innerHTML = `<img src="${escapeHtml(avatarUrl)}" alt="">`;
  if(!chatData[id]) chatData[id] = [
    {from:'them', text:'Namaste! How can I assist you with this agricultural listing today?'},
    {from:'me', text:'Hello, I would like to check availability and dispatch schedule.'}
  ];
  renderMessages();
  renderChat();
}

function renderMessages(){
  const box = document.getElementById('chatMessages');
  if(!currentChatRoom || !box) return;
  box.innerHTML = (chatData[currentChatRoom]||[]).map(m => `
    <div class="msg ${m.from==='me'?'sent':'recv'}"><div class="msg-bubble">${escapeHtml(m.text)}</div></div>`).join('');
  box.scrollTop = box.scrollHeight;
}

function handleChatKey(e){
  if(e.key==='Enter' && !e.shiftKey){
    e.preventDefault();
    sendMessage();
  }
}

function sendMessage(){
  const inp = document.getElementById('chatInput');
  if(!inp || !inp.value.trim()) return;
  if(!currentChatRoom) return showToast(t('select_first'),'warning');
  chatData[currentChatRoom].push({from:'me', text: inp.value.trim()});
  inp.value = '';
  renderMessages();
  const room = currentChatRoom;
  setTimeout(()=>{
    if(chatData[room]){
      chatData[room].push({from:'them', text:'Thank you for confirming. Our dispatch team is on standby.'});
      if(currentChatRoom===room) renderMessages();
    }
  }, 1200);
}

// ===== UTILITIES =====
function openModal(id){
  const el = document.getElementById(id);
  if(el) el.classList.add('open');
}

function closeModal(id){
  const el = document.getElementById(id);
  if(el) el.classList.remove('open');
}

function toggleNotif(){
  document.getElementById('notifPanel').classList.toggle('open');
}

function showToast(msg, type='success'){
  const box = document.getElementById('toastContainer');
  if(!box) return;
  const el = document.createElement('div');
  el.className = 'toast ' + (type!=='success' ? type : '');
  const icon = type==='error' ? 'fa-circle-xmark' : type==='warning' ? 'fa-triangle-exclamation' : 'fa-circle-check';
  el.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${escapeHtml(msg)}</span>`;
  box.appendChild(el);
  setTimeout(()=>{
    el.style.opacity='0';
    el.style.transition='opacity .3s';
    setTimeout(()=>el.remove(),300);
  }, 3500);
}

document.addEventListener('click', e => {
  const panel = document.getElementById('notifPanel');
  if(panel && panel.classList.contains('open') && !panel.contains(e.target) && !e.target.closest('.icon-btn')) {
    panel.classList.remove('open');
  }
});

document.addEventListener('DOMContentLoaded', () => {
  const savedLang = localStorage.getItem('agrolink_lang');
  lang = I18N[savedLang] ? savedLang : 'en';
  setTheme(localStorage.getItem('agrolink_theme') || 'light');
  applyI18n();

  document.querySelectorAll('.modal-overlay').forEach(m => {
    m.addEventListener('click', e => { if(e.target===m) m.classList.remove('open'); });
  });

  const savedUser = localStorage.getItem('agrolink_user');
  if(savedUser && USERS[savedUser]){
    currentUser = {...USERS[savedUser], username: savedUser};
  }
  updateUserUI();
  renderAll();
});
</script>
</body>
</html>"""

# =====================================================================
# BACKEND API & CONTROLLER
# =====================================================================
def public_user(u):
    return {k: v for k, v in u.items() if k != 'password'}

def last10(phone):
    digits = re.sub(r'\D', '', phone or '')
    return digits[-10:] if len(digits) >= 10 else ''

def find_username(identifier):
    ident = (identifier or '').strip()
    if ident in users_db:
        return ident
    key = last10(ident)
    if key:
        for uname, u in users_db.items():
            if last10(u.get('phone')) == key:
                return uname
    return None

@app.route('/')
def index():
    return render_template_string(
        HTML,
        equipment=equipment_db,
        crops=crops_db,
        transport=transport_db,
        labor=labor_db,
        posts=posts_db,
        users={k: public_user(v) for k, v in users_db.items()},
        states=STATE_COORDS,
        i18n=T,
        lang_names=LANG_NAMES,
    )

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json(silent=True) or {}
    ident = data.get('identifier') or data.get('username') or ''
    password = data.get('password', '')
    uname = find_username(ident)
    if not uname:
        return jsonify({'success': False, 'error': 'no_account'}), 404
    user = users_db[uname]
    if user['password'] != password:
        return jsonify({'success': False, 'error': 'invalid'}), 401
    return jsonify({'success': True, 'username': uname, 'user': public_user(user)})

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json(silent=True) or {}
    phone = data.get('phone', '')
    key = last10(phone)
    if not key:
        return jsonify({'success': False, 'error': 'bad_phone'}), 400
    if find_username(phone):
        return jsonify({'success': False, 'error': 'already_registered'}), 409
    state = data.get('state', 'Punjab')
    lat, lng = STATE_COORDS.get(state, [20.59, 78.96])
    role = data.get('role', 'farmer')
    default_avatars = {
        'farmer': P['u_farmer'], 'buyer': P['u_buyer'],
        'equipment_owner': P['u_owner'], 'transport': P['u_trans']
    }
    user = {
        'password': data.get('password', ''), 'role': role,
        'name': data.get('name', 'Registered Farmer'), 'phone': '+91 ' + key,
        'village': '', 'district': '', 'state': state, 'lat': lat, 'lng': lng,
        'avatar': default_avatars.get(role, P['u_farmer']), 'verified': False, 'rating': 5.0,
    }
    users_db[key] = user
    return jsonify({'success': True, 'username': key, 'user': public_user(user)})

@app.route('/api/listings', methods=['POST'])
def create_listing():
    data = request.get_json(silent=True) or {}
    kind = data.get('kind', 'equipment')
    title = (data.get('title') or '').strip()
    price = int(data.get('price') or 0)
    location = (data.get('location') or '').strip()
    description = (data.get('description') or '').strip()
    owner = data.get('owner') or 'farmer1'
    owner_name = data.get('owner_name') or 'AgroLink Member'
    extra = (data.get('extra') or '').strip()

    if not title or price <= 0 or not location:
        return jsonify({'success': False, 'error': 'invalid_listing'}), 400

    uid = str(uuid.uuid4())[:8]

    if kind == 'equipment':
        cat = data.get('category') or 'tractor'
        photo_map = {'tractor': P['tractor'], 'harvester': P['harvester'], 'drone': P['drone'], 'seeder': P['seeder'], 'rotavator': P['rotavator']}
        item = {
            'id': 'eq_' + uid, 'name': title, 'category': cat, 'price': price, 'unit': 'day',
            'location': location, 'owner': owner, 'owner_name': owner_name,
            'rating': 5.0, 'reviews': 1, 'photo': photo_map.get(cat, P['tractor']),
            'available': True, 'hp': int(extra) if extra.isdigit() else 45, 'year': 2025,
            'description': description, 'name_i18n': {}
        }
        equipment_db.insert(0, item)
    elif kind == 'crop':
        cat = data.get('category') or 'grains'
        photo_map = {'grains': P['rice'], 'vegetables': P['tomatoes'], 'fruits': P['mangoes'], 'oilseeds': P['mustard'], 'fiber': P['cotton']}
        item = {
            'id': 'cr_' + uid, 'name': title, 'category': cat, 'price': price, 'unit': 'kg',
            'quantity': int(extra) if extra.isdigit() else 500, 'location': location,
            'farmer': owner, 'farmer_name': owner_name, 'rating': 5.0, 'freshness': 'Fresh',
            'photo': photo_map.get(cat, P['rice']), 'description': description,
            'emergency': False, 'verified': True, 'name_i18n': {}
        }
        crops_db.insert(0, item)
    elif kind == 'transport':
        item = {
            'id': 'tr_' + uid, 'name': title, 'type': 'flatbed',
            'capacity': extra or '10 tons', 'price': price, 'unit': 'trip',
            'location': location, 'owner': owner, 'rating': 5.0, 'reviews': 1,
            'available': True, 'photo': P['truck_flat'], 'description': description
        }
        transport_db.insert(0, item)
    else:
        item = {
            'id': 'lb_' + uid, 'name': title, 'skills': ['Harvesting', 'Field Care'],
            'workers': int(extra) if extra.isdigit() else 6, 'daily_rate': price,
            'location': location, 'rating': 5.0, 'reviews': 1,
            'available': True, 'photo': P['labor_crew'], 'description': description
        }
        labor_db.insert(0, item)

    return jsonify({'success': True, 'item': item})

@app.route('/api/equipment')
def get_equipment():
    return jsonify(equipment_db)

@app.route('/api/crops')
def get_crops():
    return jsonify(crops_db)

@app.route('/api/posts', methods=['GET', 'POST'])
def handle_posts():
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        post = {
            'id': 'p' + str(uuid.uuid4())[:8],
            'author_name': data.get('author_name', 'Verified Farmer'),
            'avatar': data.get('avatar', P['u_farmer']),
            'title': data.get('title', ''), 'content': data.get('content', ''),
            'likes': 0, 'comments': [], 'tags': data.get('tags', []), 'time': 'Just now'
        }
        posts_db.insert(0, post)
        return jsonify({'success': True, 'post': post})
    return jsonify(posts_db)

@app.route('/api/booking', methods=['POST'])
def create_booking():
    data = request.get_json(silent=True) or {}
    booking = {
        'id': str(uuid.uuid4()), 'type': data.get('type'), 'item_id': data.get('item_id'),
        'user': data.get('user', 'guest'), 'date': datetime.now().isoformat(), 'status': 'confirmed'
    }
    bookings_db.append(booking)
    return jsonify({'success': True, 'booking': booking})

