from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import re
import time
from datetime import datetime
import os

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

API_KEY = "AIzaSyDnaICnq7h7ZTopOXmhlt7aa1TLSJKIsnM"

CITIES = {
    # SARAWAK (existing)
    "bau":            {"latitude": 1.4167,  "longitude": 110.1500, "radius": 10000},
    "bekenu":         {"latitude": 3.8333,  "longitude": 114.0167, "radius": 10000},
    "belaga":         {"latitude": 2.7000,  "longitude": 113.7833, "radius": 10000},
    "betong":         {"latitude": 1.4000,  "longitude": 111.5167, "radius": 10000},
    "bintulu":        {"latitude": 3.1667,  "longitude": 113.0333, "radius": 15000},
    "bintangor":      {"latitude": 2.1833,  "longitude": 111.6167, "radius": 10000},
    "dalat":          {"latitude": 2.6833,  "longitude": 111.3667, "radius": 10000},
    "daro":           {"latitude": 2.5000,  "longitude": 111.6167, "radius": 10000},
    "kapit":          {"latitude": 2.0167,  "longitude": 112.9333, "radius": 10000},
    "kanowit":        {"latitude": 2.1167,  "longitude": 112.2333, "radius": 10000},
    "kota samarahan": {"latitude": 1.4833,  "longitude": 110.4833, "radius": 12000},
    "kuching":        {"latitude": 1.5535,  "longitude": 110.3593, "radius": 20000},
    "lawas":          {"latitude": 4.8500,  "longitude": 115.4000, "radius": 10000},
    "limbang":        {"latitude": 4.7500,  "longitude": 115.0000, "radius": 12000},
    "lubok antu":     {"latitude": 1.0500,  "longitude": 111.7667, "radius": 10000},
    "lundu":          {"latitude": 1.6667,  "longitude": 109.8500, "radius": 10000},
    "marudi":         {"latitude": 4.1833,  "longitude": 114.3167, "radius": 10000},
    "matu":           {"latitude": 2.7000,  "longitude": 111.3667, "radius": 10000},
    "miri":           {"latitude": 4.3951,  "longitude": 113.9910, "radius": 15000},
    "mukah":          {"latitude": 2.9000,  "longitude": 112.0833, "radius": 12000},
    "pusa":           {"latitude": 1.6333,  "longitude": 111.3167, "radius": 10000},
    "saratok":        {"latitude": 1.7333,  "longitude": 111.2833, "radius": 10000},
    "sarikei":        {"latitude": 2.1167,  "longitude": 111.5167, "radius": 12000},
    "sebauh":         {"latitude": 3.0833,  "longitude": 113.0000, "radius": 10000},
    "selangau":       {"latitude": 2.7833,  "longitude": 112.5500, "radius": 10000},
    "serian":         {"latitude": 1.1667,  "longitude": 110.5667, "radius": 12000},
    "simunjan":       {"latitude": 1.2000,  "longitude": 110.9000, "radius": 10000},
    "sibu":           {"latitude": 2.2926,  "longitude": 111.8206, "radius": 15000},
    "song":           {"latitude": 2.1833,  "longitude": 112.5833, "radius": 10000},
    "sri aman":       {"latitude": 1.2333,  "longitude": 111.4667, "radius": 12000},
    "sundar":         {"latitude": 4.6667,  "longitude": 115.2333, "radius": 10000},
    "tatau":          {"latitude": 2.9833,  "longitude": 113.3667, "radius": 10000},
    
    # SABAH
    "kota kinabalu":  {"latitude": 5.9804,  "longitude": 116.0735, "radius": 20000},
    "sandakan":       {"latitude": 5.8402,  "longitude": 118.1179, "radius": 15000},
    "tawau":          {"latitude": 4.2481,  "longitude": 117.8934, "radius": 15000},
    "lahad datu":     {"latitude": 5.0323,  "longitude": 118.3402, "radius": 12000},
    "keningau":       {"latitude": 5.3391,  "longitude": 116.1628, "radius": 12000},
    "kota belud":     {"latitude": 6.3292,  "longitude": 116.4367, "radius": 10000},
    "beaufort":       {"latitude": 5.3475,  "longitude": 115.7469, "radius": 10000},
    "kudat":          {"latitude": 6.8837,  "longitude": 116.8385, "radius": 10000},
    "semporna":       {"latitude": 4.4794,  "longitude": 118.6107, "radius": 10000},
    "papar":          {"latitude": 5.7349,  "longitude": 115.9367, "radius": 10000},
    
    # KUALA LUMPUR & SELANGOR
    "kuala lumpur":   {"latitude": 3.1390,  "longitude": 101.6869, "radius": 35000},
    "petaling jaya":  {"latitude": 3.1073,  "longitude": 101.6067, "radius": 20000},
    "subang jaya":    {"latitude": 3.0445,  "longitude": 101.5846, "radius": 18000},
    "shah alam":      {"latitude": 3.0733,  "longitude": 101.5185, "radius": 20000},
    "klang":          {"latitude": 3.0327,  "longitude": 101.4450, "radius": 18000},
    "ampang":         {"latitude": 3.1500,  "longitude": 101.7644, "radius": 12000},
    "cheras":         {"latitude": 3.1094,  "longitude": 101.7451, "radius": 12000},
    "puchong":        {"latitude": 3.0333,  "longitude": 101.6167, "radius": 12000},
    "kajang":         {"latitude": 2.9922,  "longitude": 101.7885, "radius": 12000},
    "selayang":       {"latitude": 3.2594,  "longitude": 101.6517, "radius": 12000},
    "seri kembangan": {"latitude": 3.0250,  "longitude": 101.7139, "radius": 10000},
    "bangi":          {"latitude": 2.9256,  "longitude": 101.7794, "radius": 10000},
    "rawang":         {"latitude": 3.3214,  "longitude": 101.5767, "radius": 10000},
    "sepang":         {"latitude": 2.7267,  "longitude": 101.7430, "radius": 10000},
    "cyberjaya":      {"latitude": 2.9222,  "longitude": 101.6542, "radius": 10000},
    
    # PENANG
    "george town":    {"latitude": 5.4141,  "longitude": 100.3288, "radius": 20000},
    "butterworth":    {"latitude": 5.3980,  "longitude": 100.3638, "radius": 15000},
    "bukit mertajam": {"latitude": 5.3636,  "longitude": 100.4694, "radius": 15000},
    "bayan lepas":    {"latitude": 5.2972,  "longitude": 100.2661, "radius": 10000},
    "nibong tebal":   {"latitude": 5.1647,  "longitude": 100.4764, "radius": 10000},
    
    # JOHOR
    "johor bahru":    {"latitude": 1.4927,  "longitude": 103.7414, "radius": 25000},
    "skudai":         {"latitude": 1.5333,  "longitude": 103.6611, "radius": 12000},
    "muar":           {"latitude": 2.0442,  "longitude": 102.5689, "radius": 12000},
    "batu pahat":     {"latitude": 1.8550,  "longitude": 102.9331, "radius": 12000},
    "kluang":         {"latitude": 2.0308,  "longitude": 103.3186, "radius": 10000},
    "pontian":        {"latitude": 1.4872,  "longitude": 103.3897, "radius": 10000},
    "segamat":        {"latitude": 2.5156,  "longitude": 102.8156, "radius": 10000},
    "kulai":          {"latitude": 1.6564,  "longitude": 103.6000, "radius": 10000},
    "pasir gudang":   {"latitude": 1.4731,  "longitude": 103.9000, "radius": 10000},
    
    # PERAK
    "ipoh":           {"latitude": 4.5975,  "longitude": 101.0901, "radius": 15000},
    "taiping":        {"latitude": 4.8600,  "longitude": 100.7336, "radius": 12000},
    "teluk intan":    {"latitude": 4.0254,  "longitude": 101.0211, "radius": 10000},
    "kampar":         {"latitude": 4.3167,  "longitude": 101.1500, "radius": 10000},
    "kuala kangsar":  {"latitude": 4.7667,  "longitude": 100.9333, "radius": 10000},
    "sitiawan":       {"latitude": 4.2167,  "longitude": 100.6997, "radius": 10000},
    "lumut":          {"latitude": 4.2347,  "longitude": 100.6297, "radius": 10000},
    "batu gajah":     {"latitude": 4.4694,  "longitude": 101.0417, "radius": 10000},
    
    # NEGERI SEMBILAN
    "seremban":       {"latitude": 2.7258,  "longitude": 101.9424, "radius": 15000},
    "port dickson":   {"latitude": 2.5167,  "longitude": 101.8000, "radius": 10000},
    "nilai":          {"latitude": 2.8208,  "longitude": 101.7972, "radius": 10000},
    "bahau":          {"latitude": 2.8083,  "longitude": 102.3872, "radius": 10000},
    
    # MELAKA
    "malacca city":   {"latitude": 2.1896,  "longitude": 102.2501, "radius": 15000},
    "alor gajah":     {"latitude": 2.3800,  "longitude": 102.2089, "radius": 10000},
    "jasin":          {"latitude": 2.3194,  "longitude": 102.4242, "radius": 10000},
    
    # PAHANG
    "kuantan":        {"latitude": 3.8077,  "longitude": 103.3260, "radius": 15000},
    "temerloh":       {"latitude": 3.4500,  "longitude": 102.4167, "radius": 12000},
    "bentong":        {"latitude": 3.5167,  "longitude": 101.9083, "radius": 10000},
    "raub":           {"latitude": 3.7920,  "longitude": 101.8573, "radius": 10000},
    "kuala lipis":    {"latitude": 4.1833,  "longitude": 102.0500, "radius": 10000},
    "pekan":          {"latitude": 3.4917,  "longitude": 103.3953, "radius": 10000},
    
    # KEDAH
    "alor setar":     {"latitude": 6.1248,  "longitude": 100.3678, "radius": 15000},
    "sungai petani":  {"latitude": 5.6472,  "longitude": 100.4878, "radius": 15000},
    "kulim":          {"latitude": 5.3667,  "longitude": 100.5614, "radius": 12000},
    "langkawi":       {"latitude": 6.3500,  "longitude": 99.8000,  "radius": 12000},
    "jitra":          {"latitude": 6.2667,  "longitude": 100.4167, "radius": 10000},
    
    # KELANTAN
    "kota bharu":     {"latitude": 6.1256,  "longitude": 102.2381, "radius": 15000},
    "pasir mas":      {"latitude": 6.0500,  "longitude": 102.1333, "radius": 10000},
    "tanah merah":    {"latitude": 5.8000,  "longitude": 102.1500, "radius": 10000},
    "machang":        {"latitude": 5.7667,  "longitude": 102.2167, "radius": 10000},
    
    # TERENGGANU
    "kuala terengganu": {"latitude": 5.3302, "longitude": 103.1408, "radius": 15000},
    "kemaman":        {"latitude": 4.2333,  "longitude": 103.4333, "radius": 10000},
    "dungun":         {"latitude": 4.7572,  "longitude": 103.4147, "radius": 10000},
    
    # PERLIS
    "kangar":         {"latitude": 6.4414,  "longitude": 100.1986, "radius": 10000},
    "arau":           {"latitude": 6.4333,  "longitude": 100.2667, "radius": 10000},
    
    # PUTRAJAYA
    "putrajaya":      {"latitude": 2.9264,  "longitude": 101.6964, "radius": 12000},
}

CHAIN_KEYWORDS = ['7-eleven', '7e', '711', 'kfc', 'mcdonald', 'starbucks', 'watson', 'guardian']

def is_chain(name):
    return any(k in name.lower() for k in CHAIN_KEYWORDS)

def scrape_email(url):
    if not url:
        return ""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=5)
        emails = re.findall(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}', response.text)
        blacklist = ['example', 'sentry', 'wix', 'schema', 'jquery', 'png', 'jpg', 'svg']
        for email in emails:
            if not any(b in email.lower() for b in blacklist):
                return email
    except:
        pass
    return ""

def search_businesses(business_type, city_name, city_data, max_results=200):
    # Better variations for different business types
    if 'law' in business_type.lower() or 'lawyer' in business_type.lower():
        type_variations = [
            business_type,
            "law firm",
            "lawyer",
            "legal services",
            "law office",
        ]
    else:
        type_variations = [
            business_type,
            business_type + " shop",
            business_type + " services",
            business_type + " center",
            business_type + " store",
        ]

    query_variations = []
    for t in type_variations:
        query_variations.append(f"{t} in {city_name} Malaysia")
        query_variations.append(f"{t} {city_name}")

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.nationalPhoneNumber,places.types,places.websiteUri,places.googleMapsUri,places.rating,places.userRatingCount,nextPageToken"
    }

    city_aliases = {
        # Sarawak
        "kuching": ["kuching", "petra jaya", "padungan", "batu kawa", "matang", "samariang", "siol kandis", "kota samarahan"],
        "miri": ["miri", "pujut", "permyjaya", "lutong"],
        "sibu": ["sibu", "lanang", "bawang assan"],
        "bintulu": ["bintulu", "kemena", "kidurong"],
        "kota samarahan": ["kota samarahan", "samarahan"],
        "sri aman": ["sri aman", "simanggang"],
        # Sabah
        "kota kinabalu": ["kota kinabalu", "kk", "likas", "penampang", "inanam"],
        # Kuala Lumpur & Selangor
        "kuala lumpur": ["kuala lumpur", "kl", "bukit bintang", "chow kit", "bangsar", "mont kiara", "ttdi", "kuchai lama"],
        "petaling jaya": ["petaling jaya", "pj", "damansara", "ss2", "kelana jaya"],
        "subang jaya": ["subang jaya", "usj", "ss15", "ss19"],
        "shah alam": ["shah alam", "seksyen", "section"],
        "klang": ["klang", "port klang", "telok gong"],
        # Penang
        "george town": ["george town", "georgetown", "penang island", "komtar", "chulia"],
        # Johor
        "johor bahru": ["johor bahru", "jb", "taman", "bukit indah", "nusajaya"],
    }
    accepted_areas = city_aliases.get(city_name.lower(), [city_name.lower()])

    seen_names = set()
    results = []

    for query in query_variations:
        if len(results) >= max_results:
            break

        page_token = None
        # Calculate how many pages we need (20 results per page)
        max_pages = min(10, (max_results // 20) + 1)  # Cap at 10 pages per query to avoid rate limits
        
        for page in range(max_pages):
            if len(results) >= max_results:
                break

            payload = {
                "textQuery": query,
                "locationBias": {"circle": {"center": {"latitude": city_data["latitude"], "longitude": city_data["longitude"]}, "radius": city_data["radius"]}},
                "maxResultCount": 20
            }
            if page_token:
                payload["pageToken"] = page_token

            try:
                response = requests.post("https://places.googleapis.com/v1/places:searchText", headers=headers, json=payload)
                data = response.json()
                page_token = data.get("nextPageToken")

                if "places" in data:
                    for place in data["places"]:
                        name = place.get("displayName", {}).get("text", "")
                        website = place.get("websiteUri", "")
                        if is_chain(name) or name.lower() in seen_names:
                            continue
                        address = place.get("formattedAddress", "").lower()
                        if not any(area in address for area in accepted_areas):
                            continue
                        seen_names.add(name.lower())
                        results.append({
                            "city": city_name.title(),
                            "name": name,
                            "address": place.get("formattedAddress", ""),
                            "phone": place.get("nationalPhoneNumber", "N/A"),
                            "email": "",
                            "type": ", ".join(place.get("types", [])[:2]),
                            "rating": place.get("rating", "N/A"),
                            "reviews": place.get("userRatingCount", "N/A"),
                            "maps_url": place.get("googleMapsUri", ""),
                            "has_website": bool(website),
                        })
                        if len(results) >= max_results:
                            break

                if not page_token:
                    break

                time.sleep(0.5)

            except Exception as e:
                break

        time.sleep(0.3)

    # Prioritize UNACO for supermarket, grocery, or unaco searches
    if any(keyword in business_type.lower() for keyword in ['supermarket', 'grocery', 'unaco']):
        unaco_results = []
        other_results = []
        
        for result in results:
            if 'unaco' in result['name'].lower():
                unaco_results.append(result)
            else:
                other_results.append(result)
        
        # Put UNACO results first
        results = unaco_results + other_results

    return results

@app.route('/')
def index():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), 'keteq_v1.html')

@app.route('/api/search', methods=['POST'])
def search():
    data = request.get_json()
    query = data.get('query', '').lower()
    nums = re.findall(r'\d+', query)
    limit = int(nums[0]) if nums else 20

    city = 'kuching'
    for c in sorted(CITIES.keys(), key=len, reverse=True):
        if c in query:
            city = c
            break

    btype = query
    btype = re.sub(r'\d+', '', btype)
    
    stop_words = ['find', 'me', 'get', 'show', 'list', 'in', 'without', 'website', 'the', 'a', 'an']
    for word in stop_words:
        btype = re.sub(r'\b' + word + r'\b', '', btype)
    
    for c in CITIES.keys():
        btype = re.sub(r'\b' + c + r'\b', '', btype)
    
    btype = ' '.join(btype.split())

    results = search_businesses(btype.strip(), city, CITIES[city], limit)
    return jsonify({'success': True, 'count': len(results), 'results': results})

@app.route('/api/save-email', methods=['POST'])
def save_email():
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({'success': False, 'error': 'No email provided'}), 400
        
        # Save email to file with timestamp
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open('beta_emails.txt', 'a') as f:
            f.write(f"{timestamp} | {email}\n")
        
        return jsonify({'success': True, 'message': 'Email saved'})
    except Exception as e:
        print(f"Error saving email: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Go to: http://localhost:5000")
    app.run(debug=True, port=5000)
