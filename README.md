# IP Insight – IP Address Information Tool

IP Insight is a beginner-friendly, educational cybersecurity web application built with Python, Flask, and custom HTML/CSS/JS. It allows students and defense analysts to validate IPv4 and IPv6 addresses, inspect key routing classifications, perform reverse DNS hostname resolutions, and retrieve regional geolocation/ISP information.

This project is strictly designed for **passive defensive security research**. It does not perform any unauthorized active network probing, port scans, or exploitation.

---

## Features

1. **Dual Address Support**: Seamlessly parses and validates both **IPv4** and **IPv6** input syntax.
2. **Standard IETF IP Classifications**: Highlights whether the IP is:
   * **Global** (public internet routable)
   * **Private** (local network, RFC 1918)
   * **Loopback** (localhost, e.g., `127.0.0.1`)
   * **Link-local** (autoconfigured, e.g., `169.254.x.x`)
   * **Multicast**
   * **Reserved / Future use**
3. **Passive Reverse DNS Lookup**: Queries local DNS servers for the Pointer (PTR) record of the IP address without active probing.
4. **Geolocation Mapping**: Fetches public location details (Country, Region, City, Time Zone) and ISP/ASN registry data for global addresses using a free, rate-limited public API (`ip-api.com`).
5. **Interactive Mapping**: Plots the approximate geolocation on an interactive visual map (Leaflet.js).
6. **Graceful Error Handling**: Detects and alerts the user to invalid inputs, missing DNS records, internet connection timeouts, or API rate limits without throwing confusing Python tracebacks.

---

## Technologies Used

* **Python 3**: Core language logic.
* **Flask**: Lightweight Python web framework to build server APIs.
* **ipaddress**: Python Standard Library module for IP address validation and classification.
* **socket**: Python Standard Library module for reverse DNS resolution.
* **requests**: HTTP client for requesting geolocation details.

---

## Project Structure

```text
IP-Insight/
│
├── app.py              # Flask server routes (API endpoints) and routing logic
├── ip_utils.py         # Parsing, validation, and classification helpers
├── dns_utils.py        # Reverse DNS lookup wrappers & socket exception handling
├── api_utils.py        # External geolocation API request logic & HTTP handling
├── requirements.txt    # Declared project library dependencies
├── README.md           # This documentation guide
├── .env.example        # Environment variables configuration template
├── .gitignore          # File exclusions template (removes __pycache__, envs, secrets)
│
├── templates/          # HTML templates directory
│   └── index.html      # Front-end SPA dashboard with custom CSS & JavaScript
│
└── screenshots/        # Folder to store application screen captures
```

---

## Installation Instructions

### Prerequisites
Make sure you have **Python 3.8+** installed on your system. You can verify your version by running:
```bash
python --version
```

### Setup Steps (Windows/macOS/Linux)

1. **Clone or Open the Folder**
   Open the `IP-Insight` directory in your IDE (e.g., VS Code).

2. **Create a Virtual Environment (Recommended)**
   Using a virtual environment prevents packaging conflicts:
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment**
   * **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   * **Windows (CMD)**:
     ```cmd
     .\venv\Scripts\activate.bat
     ```
   * **macOS / Linux**:
     ```bash
     source venv/bin/activate
     ```

4. **Install Dependencies**
   Install the required external libraries using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run the Application

With the virtual environment active, launch the Flask server from your terminal:
```bash
python app.py
```

Once running, Flask will start a local server at `http://127.0.0.1:5000`. Open this URL in your web browser to access the dashboard.

---

## Example Usage

### 1. Global IPv4 Address Analysis
* **Input**: `8.8.8.8`
* **Expected Result**:
  * Validated as an IPv4 address.
  * Classified as **Global/Public**.
  * Reverse DNS successfully resolves to `dns.google`.
  * Geolocation places it in the United States, pointing to Google LLC's ISP/ASN.

### 2. Private IPv4 Address Analysis
* **Input**: `192.168.1.1`
* **Expected Result**:
  * Validated as an IPv4 address.
  * Classified as **Private (RFC 1918)**.
  * Reverse DNS returns no PTR record (typical for home router addresses).
  * Geolocation maps are cleanly skipped with an educational warning explaining that private IPs do not exist on the public internet.

### 3. IPv6 Address Analysis
* **Input**: `2001:4860:4860::8888`
* **Expected Result**:
  * Validated as an IPv6 address.
  * Classified as **Global**.
  * Reverse DNS resolves to Google DNS hostname.

### 4. Invalid Address Handling
* **Input**: `999.1.1.1` or `not-an-ip`
* **Expected Result**:
  * Clean error banner warning: `"Invalid IP format..."` with standard IP syntax descriptions.

---

## Screenshots

*(When running the application, you can capture screenshots of your dashboard in action and save them in the `screenshots/` directory for your portfolio.)*

---

## Security and Privacy Notes

* **Passive Analysis**: This tool performs **zero active scanning** (such as SYN packets, port scans, or service fingerprinting) against the target IP. It only queries local DNS servers and public WHOIS-like geolocation registries.
* **No Storage**: IP Insight is stateless. User-entered IP addresses are processed in memory and never written to a local database, disk, or permanent log file.
* **No API Key Storage**: The geolocation module leverages a public endpoint requiring no API key. A `.env.example` file is included as a template to demonstrate best practices for storing credential variables securely.

---

## Future Improvements

* **API Authentication Integration**: Add options for authenticated, higher-rate APIs (like paid tiers of `ipinfo.io` or `MaxMind GeoIP2`).
* **WHOIS Lookup**: Integrate passive WHOIS queries to see the domain registrar, owner registration contacts, and creation dates.
* **Threat Intelligence Feeds**: Cross-reference the checked IP address against public blocklists and reputation feeds (e.g., AbuseIPDB, AlienVault OTX) to check if the IP has been reported for malicious activity.
* **Local Subnet Calculator**: For private IPs, add a calculator showing network boundaries, broadcast addresses, and available host ranges based on custom CIDR masks.
