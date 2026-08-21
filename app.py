import os
import platform
import socket
import requests
from flask import Flask, render_template, request, jsonify
from ip_utils import analyze_ip
from dns_utils import reverse_dns_lookup
from api_utils import get_geolocation_info

# Initialize Flask application
app = Flask(__name__)

# Cache for the hosting server's public geolocation details to avoid rate-limiting
_server_geo_cache = None

def fetch_server_geolocation():
    """
    Fetches the public IP and geolocation of the machine running this Flask app.
    Caches the results locally to avoid unnecessary API requests.
    """
    global _server_geo_cache
    if _server_geo_cache is not None:
        return _server_geo_cache

    try:
        # Calling ip-api without an IP query returns the public IP details of the requester.
        response = requests.get("http://ip-api.com/json/", timeout=3)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                _server_geo_cache = {
                    "public_ip": data.get("query", "N/A"),
                    "isp": data.get("isp", "N/A"),
                    "country": data.get("country", "N/A"),
                    "city": data.get("city", "N/A"),
                    "latitude": data.get("lat"),
                    "longitude": data.get("lon")
                }
                return _server_geo_cache
    except Exception:
        # Fail silently and let the fallback execute if offline or API errors occur
        pass

    # Fallback mock/offline state
    return {
        "public_ip": "127.0.0.1 (Localhost / Offline)",
        "isp": "Local Development Network",
        "country": "Private Network",
        "city": "Unknown",
        "latitude": 0.0,
        "longitude": 0.0
    }

@app.route("/")
def index():
    """
    Renders the main single-page application (SPA) dashboard frontend.
    """
    return render_template("index.html")

@app.route("/api/server-info")
def api_server_info():
    """
    Diagnostics endpoint that returns system specifications of the hosting
    server (OS, Python version, hostname, local IP) along with its public Geolocation.
    """
    local_ip = "127.0.0.1"
    try:
        # Establish a dummy socket connection to get the active network interface IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    server_geo = fetch_server_geolocation()

    return jsonify({
        "hostname": socket.gethostname(),
        "os": f"{platform.system()} {platform.release()}",
        "python_version": platform.python_version(),
        "local_ip": local_ip,
        "geolocation": server_geo
    })

@app.route("/api/lookup")
def api_lookup():
    """
    API endpoint that accepts an IP address, validates it, runs passive reverse
    DNS lookups, and retrieves public geolocation metadata.
    """
    ip_query = request.args.get("ip", "").strip()
    
    if not ip_query:
        return jsonify({
            "is_valid": False,
            "error": "IP address query parameter is empty. Please enter an IP."
        }), 400
        
    # Attempt to resolve hostname to IP if it's not a direct IP format
    target_ip = ip_query
    resolved_from = None
    try:
        import ipaddress
        ipaddress.ip_address(ip_query)
    except ValueError:
        try:
            target_ip = socket.gethostbyname(ip_query)
            resolved_from = ip_query
        except Exception:
            # Let it fail in analyze_ip if resolution failed
            pass

    # 1. Validate and classify the IP address
    ip_analysis = analyze_ip(target_ip)
    
    if not ip_analysis["is_valid"]:
        return jsonify({
            "is_valid": False,
            "error": ip_analysis["error"]
        })
        
    # 2. Run passive reverse DNS pointer lookup
    dns_res = reverse_dns_lookup(ip_analysis["ip_address"])
    
    # 3. Retrieve registry geolocation details if the IP has a global route
    geo_res = None
    public_egress = None
    if ip_analysis["is_global"]:
        geo_res = get_geolocation_info(ip_analysis["ip_address"])
    else:
        geo_res = {
            "success": False,
            "error_type": "Local Scope Range",
            "message": "Geolocation bypassed: IP resides within a private, loopback, or reserved network block."
        }
        # If the queried IP is private/local, fetch the public egress IP of the hosting network
        public_egress = fetch_server_geolocation()
        
    # Compile and return unified telemetry JSON payload
    return jsonify({
        "is_valid": True,
        "ip_address": ip_analysis["ip_address"],
        "resolved_from": resolved_from,
        "version": ip_analysis["version"],
        "category": ip_analysis["category"],
        "is_global": ip_analysis["is_global"],
        "is_private": ip_analysis["is_private"],
        "is_loopback": ip_analysis["is_loopback"],
        "is_link_local": ip_analysis["is_link_local"],
        "is_multicast": ip_analysis["is_multicast"],
        "is_reserved": ip_analysis["is_reserved"],
        "is_unspecified": ip_analysis["is_unspecified"],
        "ip_class": ip_analysis.get("ip_class", "N/A"),
        "dns_record": dns_res,
        "geolocation": geo_res,
        "public_egress": public_egress
    })

if __name__ == "__main__":
    # Start local development server on http://localhost:5000
    app.run(host="127.0.0.1", port=5000, debug=True)
